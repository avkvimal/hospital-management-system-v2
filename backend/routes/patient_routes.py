from flask import Blueprint, request, jsonify, current_app
from functools import wraps
from datetime import datetime, timedelta
import uuid
import jwt
import logging

from config import Config
from controllers.extensions import db, cache

from models import User, Doctor, Department, Appointment, Treatment, PatientProfile, Payment

# Import task from separate module (avoids circular import)
from utils.tasks import export_patient_history_csv

logger = logging.getLogger(__name__)
patient_bp = Blueprint('patient_bp', __name__)


def patient_required(fn):
    @wraps(fn)
    def decorated(*args, **kwargs):
        token = request.headers.get("Authorization", None)
        if not token:
            return jsonify({'msg': 'Missing token'}), 401
        if token.startswith('Bearer '):
            token = token.split(" ")[1]
        try:
            payload = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
            if payload['role'] != 'patient':
                return jsonify({'msg': 'Unauthorized'}), 403
            
            request.user_id = payload['sub']
        except Exception as e:
            logger.error(f"Token decode error: {str(e)}")
            return jsonify({'msg': 'Invalid token'}), 401
        return fn(*args, **kwargs)
    return decorated

# Patient Dashboard
@patient_bp.route('/api/patient/dashboard', methods=['GET'])
@patient_required
def get_dashboard():
    # 1. Get the Patient Profile ID
    user = User.query.get(request.user_id)
    if not user or not user.patient_profile:
        return jsonify({'msg': 'Patient profile not found'}), 404
    
    patient_id = user.patient_profile.id

    # 2. Fetch Departments (For the booking dropdown)
    departments = Department.query.all()
    dept_list = [{'id': d.id, 'name': d.name} for d in departments]

    # 3. Fetch UPCOMING Appointments (Status = 'booked')
    upcoming_appts = Appointment.query.filter_by(
        patient_id=patient_id, 
        status='booked'
    ).order_by(Appointment.appointment_datetime.asc()).all()

    appt_list = []
    for appt in upcoming_appts:
        appt_list.append({
            'id': appt.id,
            'doctor_name': appt.doctor.user.name if appt.doctor else "Unknown",
            'department': appt.doctor.department.name if (appt.doctor and appt.doctor.department) else "-",
            'date': appt.appointment_datetime.strftime("%Y-%m-%d"),
            'time': appt.appointment_datetime.strftime("%H:%M"),
            'status': appt.status
        })

    return jsonify({
        'departments': dept_list,
        'appointments': appt_list
    })


# Search Doctors
@patient_bp.route('/api/patient/doctors/search', methods=['GET'])
@patient_required
def search_doctors():
    q = request.args.get('q', '')
    department_id = request.args.get('department_id')
    
    query = Doctor.query.join(User)
    
    if department_id:
        query = query.filter(Doctor.department_id == department_id)
    
    if q:
        query = query.filter(
            (User.name.ilike(f"%{q}%")) |
            (Doctor.specialization.ilike(f"%{q}%"))
        )
    
    doctors = query.all()
    doctor_list = []
    for d in doctors:
        avail_count = 0
        if d.availability:
            if isinstance(d.availability, list):
                avail_count = sum(len(day.get('slots', [])) for day in d.availability)
            elif isinstance(d.availability, dict):
                avail_count = sum(len(slots) for slots in d.availability.values())

        doctor_list.append({
            "id": d.id,
            "name": d.user.name, 
            "specialization": d.specialization,
            "is_available": d.is_available,
            "consultation_fee": d.consultation_fee,
            "total_available_slots": avail_count 
        })
    return jsonify(doctor_list)


# Get Doctor Availability
# (Manual caching with matching key for easy invalidation)
@patient_bp.route('/api/patient/doctor/<int:doctor_id>/availability', methods=['GET'])
@patient_required
def get_availability(doctor_id):
    from controllers.extensions import cache
    cache_key = f"doctor_availability_{doctor_id}"
    avail_data = cache.get(cache_key)

    if avail_data is None:
        doctor = Doctor.query.get_or_404(doctor_id)
        raw_avail = doctor.availability or []

        # Normalize to list format if dict (legacy support)
        if isinstance(raw_avail, dict):
            normalized = []
            for date_str, slots in raw_avail.items():
                normalized.append({'date': date_str, 'slots': slots})
            raw_avail = normalized

        # Filter to next 7 days ONLY for patients
        from datetime import datetime, timedelta
        today = datetime.now().date()
        future_avail = []
        
        for item in raw_avail:
            if 'date' in item:
                try:
                    item_date = datetime.strptime(item['date'], '%Y-%m-%d').date()
                    if today <= item_date <= (today + timedelta(days=7)):
                        future_avail.append(item)
                except:
                    continue
        
        avail_data = future_avail
        cache.set(cache_key, avail_data, timeout=60)

    return jsonify({'availability': {item['date']: {'slots': item['slots']} for item in avail_data}})

# Book Appointment (NEW DOCTOR-SPECIFIC ROUTE - REPLACES OLD GENERIC ONE)
@patient_bp.route('/api/patient/doctor/<int:doctor_id>/book', methods=['POST'])
@patient_required
def book_appointment(doctor_id):
    data = request.get_json()
    print(f"📋 Received booking data: {data}")  # DEBUG
    
    required = ['date', 'slot', 'reason']
    if not all(data.get(field) for field in required):
        print(f"❌ Missing required fields")  # DEBUG
        return jsonify({'msg': 'Date, slot, and reason are required'}), 400

    try:
        # Parse date and slot
        date_str = data['date']
        slot = data['slot']
        print(f"📅 Booking for: {date_str}, Slot: {slot}")  # DEBUG
        
        start_time_str = slot.split(' - ')[0]
        appointment_datetime = datetime.fromisoformat(f"{date_str}T{start_time_str}:00")
        date_obj = appointment_datetime.date()
        print(f"⏰ Parsed datetime: {appointment_datetime}")  # DEBUG

        # Fetch doctor and patient
        doctor = Doctor.query.get_or_404(doctor_id)
        user = User.query.get(request.user_id)
        if not user or not user.patient_profile:
            print(f"❌ Patient profile not found")  # DEBUG
            return jsonify({'msg': 'Patient profile not found'}), 404
        patient_id = user.patient_profile.id
        print(f"👤 Patient ID: {patient_id}, Doctor ID: {doctor_id}")  # DEBUG

        # Check for existing booking
        existing_patient_booking = Appointment.query.filter(
            Appointment.patient_id == patient_id,
            Appointment.doctor_id == doctor_id,
            db.func.date(Appointment.appointment_datetime) == date_obj,
            Appointment.status.in_(['booked', 'in_progress'])
        ).first()
        if existing_patient_booking:
            print(f"❌ Duplicate booking detected")  # DEBUG
            return jsonify({'msg': 'You already have a booking with this doctor on the selected date.'}), 409

        # Check if slot is available
        print(f"🔍 Checking slot availability...")  # DEBUG
        print(f"🔍 Doctor availability data: {doctor.availability}")  # DEBUG
        
        slot_available = doctor.has_slot_available(date_str, slot)
        print(f"🔍 Slot available result: {slot_available}")  # DEBUG
        
        if not slot_available:
            print(f"❌ Slot not available")  # DEBUG
            return jsonify({'msg': 'Selected slot is no longer available.'}), 409

        # Check capacity
        current_count = Appointment.query.filter(
            Appointment.doctor_id == doctor_id,
            Appointment.status.in_(['booked', 'in_progress']),
            Appointment.appointment_datetime == appointment_datetime
        ).count()
        print(f"📊 Current appointment count: {current_count}/5")  # DEBUG
        
        if current_count >= 5:
            print(f"❌ Slot full")  # DEBUG
            return jsonify({'msg': 'This slot is fully booked.'}), 409

        # Create appointment
        print(f"✅ Creating appointment...")  # DEBUG
        appointment = Appointment(
            patient_id=patient_id,
            doctor_id=doctor_id,
            appointment_datetime=appointment_datetime,
            reason=data['reason'],
            original_slot=slot
        )
        appointment.generate_code()
        print(f"🎫 Generated code: {appointment.appointment_code}")  # DEBUG
        
        db.session.add(appointment)
        db.session.flush()

        # Recheck count
        new_count = Appointment.query.filter(
            Appointment.doctor_id == doctor_id,
            Appointment.status.in_(['booked', 'in_progress']),
            Appointment.appointment_datetime == appointment_datetime
        ).count()
        print(f"📊 New count after flush: {new_count}/5")  # DEBUG
        
        if new_count > 5:
            print(f"❌ Race condition - rolling back")  # DEBUG
            db.session.rollback()
            return jsonify({'msg': 'Slot was taken by another patient. Please try again.'}), 409

        # Remove slot if full
        if new_count >= 5:
            print(f"🗑️ Removing slot from availability...")  # DEBUG
            success = appointment.book_slot()
            print(f"🗑️ Slot removal result: {success}")  # DEBUG
            
            if not success:
                db.session.rollback()
                print(f"❌ book_slot() failed")  # DEBUG
                return jsonify({'msg': 'Booking failed during slot management.'}), 409

        # Clear cache
        try:
            from controllers.extensions import cache
            cache_key = f"doctor_availability_{doctor_id}"
            cache.delete(cache_key)
            print(f"🗑️ Cache cleared")  # DEBUG
        except Exception as e:
            print(f"⚠️ Cache clear failed: {e}")  # DEBUG

        # Create payment
        payment = Payment(
            appointment_id=appointment.id,
            amount=doctor.consultation_fee,
            payment_method='online'
        )
        db.session.add(payment)
        print(f"💰 Payment record created: ${doctor.consultation_fee}")  # DEBUG

        db.session.commit()
        print(f"✅ Booking successful!")  # DEBUG

        return jsonify({
            'msg': 'Appointment booked successfully',
            'id': appointment.id,
            'code': appointment.appointment_code
        }), 201

    except ValueError as e:
        db.session.rollback()
        print(f"❌ ValueError: {e}")  # DEBUG
        return jsonify({'msg': 'Invalid date or slot format.'}), 400
    except Exception as e:
        db.session.rollback()
        print(f"❌ Exception: {str(e)}")  # DEBUG
        import traceback
        traceback.print_exc()  # Full stack trace
        return jsonify({'msg': f'Booking failed: {str(e)}'}), 500

@patient_bp.route('/api/patient/appointment/<int:appointment_id>/cancel', methods=['PUT'])
@patient_required
def cancel_appointment(appointment_id):
    user_id = request.user_id
    
    appt = Appointment.query.join(PatientProfile).filter(
        Appointment.id == appointment_id,
        PatientProfile.user_id == user_id
    ).first_or_404()
    
    appt.cancel() 
    
    db.session.commit()
    return jsonify({'msg': 'Appointment cancelled successfully'})


@patient_bp.route('/api/patient/history', methods=['GET'])
@patient_required
def get_history():
    user = User.query.get(request.user_id)
    if not user or not user.patient_profile: return jsonify([]), 200

    all_appts = Appointment.query.filter_by(patient_id=user.patient_profile.id)\
        .order_by(Appointment.appointment_datetime.desc()).all()

    history_list = []
    for appt in all_appts:
        treatment = appt.treatments[0] if appt.treatments else None
        diag = treatment.diagnosis if treatment else ('Upcoming' if appt.status == 'booked' else '-')
        
        history_list.append({
            'id': appt.id,
            'code': appt.appointment_code,
            'date': appt.appointment_datetime.strftime("%Y-%m-%d"),
            'time': appt.appointment_datetime.strftime("%H:%M"),
            'doctor': appt.doctor.user.name if appt.doctor else "Unknown",
            'status': appt.status,
            'diagnosis': diag,
            'prescription': treatment.prescription if treatment else '-',
            'notes': treatment.notes if treatment else '-'
        })

    return jsonify(history_list)


@patient_bp.route('/api/patient/profile', methods=['PUT', 'GET'])
@patient_required
def handle_profile():
    user = User.query.get_or_404(request.user_id)
    patient_profile = user.patient_profile
    
    if request.method == 'GET':
        if not patient_profile: return jsonify({'msg': 'Profile not found'}), 404
        return jsonify({
            'name': user.name,
            'email': user.email,
            'mobile': user.mobile or '',
            'address': user.address or '',
            'pin_code': user.pin_code or '',
            'blood_group': patient_profile.blood_group or '',
            'emergency_contact': patient_profile.emergency_contact or ''
        })

    data = request.get_json()
    if 'name' in data: user.name = data['name']
    if 'email' in data: user.email = data['email']
    if 'mobile' in data: user.mobile = data['mobile']
    if 'address' in data: user.address = data['address']
    if 'pin_code' in data: user.pin_code = data['pin_code']
    if 'blood_group' in data: patient_profile.blood_group = data['blood_group']
    if 'emergency_contact' in data: patient_profile.emergency_contact = data['emergency_contact']
    
    db.session.commit()
    return jsonify({'msg': 'Profile updated successfully'})


@patient_bp.route('/api/patient/export-csv', methods=['POST'])
@patient_required
def trigger_csv_export():
    try:
        user = User.query.get(request.user_id)
        task = export_patient_history_csv.delay(user.patient_profile.id, user.email, user.name)
        return jsonify({'msg': 'Export started', 'task_id': task.id}), 202
    except Exception as e:
        return jsonify({'error': str(e)}), 500