from flask import Blueprint, request, jsonify, current_app
from functools import wraps
from datetime import datetime, timedelta
import uuid
import jwt
import logging

from config import Config
from controllers.extensions import db, cache

from models import User, Doctor, Department, Appointment, Treatment, PatientProfile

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


# Search Doctors (Enhanced with Availability Summary)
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


# Get Doctor Availability (For Booking UI - Next 7 Days)
@patient_bp.route('/api/patient/doctor/<int:doctor_id>/availability', methods=['GET'])
@patient_required
def get_doctor_availability(doctor_id):
    try:
        cache_key = f"doctor_availability_{doctor_id}"
        
        # Check cache - FIXED: Access cache directly from extensions
        cached_result = cache.get(cache_key)
        if cached_result:
            logger.info(f"Cache HIT for doctor {doctor_id} availability")
            return jsonify(cached_result)
        
        # Query database
        doctor = Doctor.query.get(doctor_id)
        if not doctor:
            logger.error(f"Doctor {doctor_id} not found")
            return jsonify({'error': 'Doctor not found', 'msg': 'Doctor not found'}), 404
        
        # Verify doctor has a user relationship
        if not doctor.user:
            logger.error(f"Doctor {doctor_id} has no associated user")
            return jsonify({'error': 'Doctor profile incomplete', 'msg': 'Doctor profile incomplete'}), 500
        
        current_date = datetime.now() 
        availability_data = {}
        
        # Handle null or missing availability
        raw_av = doctor.availability
        if raw_av is None:
            raw_av = []
            logger.warning(f"Doctor {doctor_id} has no availability configured")

        for i in range(7):
            check_date = current_date + timedelta(days=i)
            date_str = check_date.strftime('%Y-%m-%d')
            day_name = check_date.strftime('%A')
            
            slots = []

            try:
                # Handle list format
                if isinstance(raw_av, list):
                    day_record = next((item for item in raw_av if item.get('date') == date_str), None)
                    if day_record and 'slots' in day_record:
                        slots = day_record.get('slots', [])
                
                # Handle dict format
                elif isinstance(raw_av, dict):
                    slots = raw_av.get(date_str, [])
                
                # Ensure slots is always a list
                if not isinstance(slots, list):
                    slots = []
                    
            except Exception as e:
                logger.error(f"Error processing availability for date {date_str}: {str(e)}")
                slots = []

            availability_data[date_str] = {
                'day_name': day_name,
                'slots': slots
            }
        
        result = {
            'doctor_name': doctor.user.name,
            'specialization': doctor.specialization or 'General Practitioner',
            'availability': availability_data
        }
        
        # Cache for 5 minutes - FIXED: Access cache directly
        try:
            cache.set(cache_key, result, timeout=300)
            logger.info(f"Cache SET for doctor {doctor_id} availability")
        except Exception as e:
            logger.warning(f"Failed to cache availability: {str(e)}")
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Unexpected error in get_doctor_availability: {str(e)}", exc_info=True)
        return jsonify({
            'error': 'Failed to load availability',
            'msg': 'An unexpected error occurred. Please try again later.'
        }), 500

# Book Appointment (Enhanced with Slot Booking)
@patient_bp.route('/api/patient/appointment', methods=['POST'])
@patient_required
def book_appointment():
    data = request.get_json()
    user_id = request.user_id
    
    patient_profile = PatientProfile.query.filter_by(user_id=user_id).first()
    if not patient_profile:
        return jsonify({'msg': 'Patient profile not found'}), 404

    doctor_id = data.get('doctor_id')
    date_str = data.get('appointment_datetime') 
    
    try:
        appt_datetime = datetime.fromisoformat(date_str)
    except ValueError:
        return jsonify({'msg': 'Invalid date format. Use ISO format.'}), 400

    if Appointment.has_conflict(doctor_id, appt_datetime):
        return jsonify({'msg': 'This time slot is unavailable or conflicts with existing appointments.'}), 409

    code = str(uuid.uuid4())[:8].upper()

    appointment = Appointment(
        appointment_code=code,
        patient_id=patient_profile.id,
        doctor_id=doctor_id,
        appointment_datetime=appt_datetime,
        reason=data.get('reason', ''),
        status='booked'
    )
    
    db.session.add(appointment)
    
    try:
        if not appointment.book_slot():
            db.session.rollback()
            return jsonify({'msg': 'Slot no longer available. Please try another time.'}), 409
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({'msg': 'Booking failed due to availability issue.'}), 500
    
    return jsonify({'msg': 'Appointment booked successfully', 'id': appointment.id, 'code': appointment.appointment_code})


# Cancel Appointment (Enhanced with Slot Restoration)
@patient_bp.route('/api/patient/appointment/<int:appointment_id>/cancel', methods=['PUT'])
@patient_required
def cancel_appointment(appointment_id):
    user_id = request.user_id
    
    appt = Appointment.query.join(PatientProfile).filter(
        Appointment.id == appointment_id,
        PatientProfile.user_id == user_id
    ).first_or_404()
    
    appt._restore_slot()
    appt.cancel()
    
    db.session.commit()
    return jsonify({'msg': 'Appointment cancelled and slot restored successfully'})


# Medical History
@patient_bp.route('/api/patient/history', methods=['GET'])
@patient_required
def get_history():
    user = User.query.get(request.user_id)
    if not user or not user.patient_profile:
        return jsonify([]), 200

    patient_id = user.patient_profile.id

    all_appts = Appointment.query.filter_by(patient_id=patient_id)\
        .order_by(Appointment.appointment_datetime.desc()).all()

    history_list = []
    for appt in all_appts:
        treatment = appt.treatments[0] if appt.treatments else None
        
        diag_text = treatment.diagnosis if treatment else '-'
        if appt.status == 'booked':
            diag_text = 'Upcoming'
        elif appt.status == 'cancelled':
            diag_text = 'Cancelled'

        history_list.append({
            'id': appt.id,
            'code': appt.appointment_code,
            'date': appt.appointment_datetime.strftime("%Y-%m-%d"),
            'time': appt.appointment_datetime.strftime("%H:%M"),
            'doctor': appt.doctor.user.name if appt.doctor else "Unknown",
            'status': appt.status,
            'diagnosis': diag_text,
            'prescription': treatment.prescription if treatment else '-',
            'notes': treatment.notes if treatment else '-'
        })

    return jsonify(history_list)


# Update Patient Profile (Optional: For Editing Profile)
@patient_bp.route('/api/patient/profile', methods=['PUT'])
@patient_required
def update_profile():
    data = request.get_json()
    user = User.query.get_or_404(request.user_id)
    patient_profile = user.patient_profile
    
    if 'name' in data:
        user.name = data['name']
    if 'email' in data:
        user.email = data['email']
    if 'mobile' in data:
        user.mobile = data['mobile']
    if 'address' in data:
        user.address = data['address']
    if 'pin_code' in data:
        user.pin_code = data['pin_code']
    
    if 'blood_group' in data:
        patient_profile.blood_group = data['blood_group']
    if 'emergency_contact' in data:
        patient_profile.emergency_contact = data['emergency_contact']
    
    db.session.commit()
    return jsonify({'msg': 'Profile updated successfully'})

@patient_bp.route('/api/patient/profile', methods=['GET'])
@patient_required
def get_profile():
    """Get patient profile data"""
    user = User.query.get_or_404(request.user_id)
    patient_profile = user.patient_profile
    if not patient_profile:
        return jsonify({'msg': 'Patient profile not found'}), 404
    return jsonify({
        'name': user.name,
        'email': user.email,
        'mobile': user.mobile or '',
        'address': user.address or '',
        'pin_code': user.pin_code or '',
        'blood_group': patient_profile.blood_group or '',
        'emergency_contact': patient_profile.emergency_contact or ''
    }), 200

# Export History as CSV (Async Job via Celery) - SIMPLIFIED AND FIXED
@patient_bp.route('/api/patient/export-csv', methods=['POST'])
@patient_required
def trigger_csv_export():
    """Trigger async CSV export task"""
    try:
        # Get user and patient profile
        user = User.query.get(request.user_id)
        if not user:
            logger.error(f"User not found for ID: {request.user_id}")
            return jsonify({'msg': 'User not found'}), 404
        
        patient_profile = user.patient_profile
        if not patient_profile:
            logger.error(f"Patient profile not found for user: {request.user_id}")
            return jsonify({'msg': 'Patient profile not found'}), 404

        patient_id = patient_profile.id
        email = user.email
        name = user.name

        logger.info(f"Triggering export for patient_id={patient_id}, email={email}, name={name}")

        # Trigger Celery task
        task = export_patient_history_csv.delay(patient_id, email, name)
        
        logger.info(f"Task created with ID: {task.id}")
        
        return jsonify({
            'msg': 'Export job started successfully',
            'task_id': task.id,
            'status': task.state
        }), 202

    except Exception as e:
        logger.error(f"Error triggering export: {str(e)}", exc_info=True)
        return jsonify({'msg': 'Failed to start export', 'error': str(e)}), 500


# Payment route (fixed patient_id comparison)
@patient_bp.route('/api/patient/appointment/<int:appt_id>/pay', methods=['POST'])
@patient_required
def pay_appointment(appt_id):
    user_id = request.user_id
    
    # Get user's patient profile
    user = User.query.get(user_id)
    if not user or not user.patient_profile:
        return jsonify({'msg': 'Patient profile not found'}), 404
    
    patient_profile_id = user.patient_profile.id
    
    # Get appointment and verify it belongs to this patient
    appt = Appointment.query.get_or_404(appt_id)
    if appt.patient_id != patient_profile_id:
        return jsonify({'msg': 'Unauthorized'}), 403
    
    # In real app: integrate Razorpay, Stripe, etc.
    appt.paid = True
    db.session.commit()
    
    return jsonify({'msg': 'Payment successful'})

@patient_bp.route('/api/patient/history/export', methods=['POST', 'OPTIONS'])
@patient_required
def export_history_csv_alias():
    """Alias for trigger_csv_export - handles old endpoint name"""
    try:
        user = User.query.get(request.user_id)
        if not user:
            logger.error(f"User not found for ID: {request.user_id}")
            return jsonify({'msg': 'User not found'}), 404
        
        patient_profile = user.patient_profile
        if not patient_profile:
            logger.error(f"Patient profile not found for user: {request.user_id}")
            return jsonify({'msg': 'Patient profile not found'}), 404

        patient_id = patient_profile.id
        email = user.email
        name = user.name

        logger.info(f"Triggering export (via alias) for patient_id={patient_id}, email={email}, name={name}")

        task = export_patient_history_csv.delay(patient_id, email, name)
        
        logger.info(f"Task created with ID: {task.id}")
        
        return jsonify({
            'msg': 'Export job started successfully',
            'task_id': task.id,
            'status': task.state
        }), 202

    except Exception as e:
        logger.error(f"Error triggering export: {str(e)}", exc_info=True)
        return jsonify({'msg': 'Failed to start export', 'error': str(e)}), 500