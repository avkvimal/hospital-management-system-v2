from flask import Blueprint, request, jsonify
from functools import wraps
from datetime import datetime, timezone
import pytz
import jwt

from config import Config
from controllers.extensions import db
from models import User, Doctor, Appointment, Treatment

doctor_bp = Blueprint('doctor_bp', __name__)

# Security Decorator
def doctor_required(fn):
    @wraps(fn)
    def decorated(*args, **kwargs):
        token = request.headers.get("Authorization")
        if not token:
            return jsonify({'msg': 'Missing token'}), 401
        
        # Handle "Bearer " prefix
        if token.startswith('Bearer '):
            token = token.split(" ")[1]
            
        try:
            payload = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
            if payload['role'] != 'doctor':
                return jsonify({'msg': 'Unauthorized access'}), 403
            
            request.current_user_id = payload['sub']
            
        except jwt.ExpiredSignatureError:
            return jsonify({'msg': 'Token has expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'msg': 'Invalid token'}), 401
            
        return fn(*args, **kwargs)
    return decorated

def get_current_doctor():
    """Helper to find the Doctor profile of the currently logged-in user"""
    user_id = getattr(request, 'current_user_id', None)
    doctor = Doctor.query.filter_by(user_id=user_id).first()
    return doctor

# Doctor Dashboard
@doctor_bp.route('/api/doctor/dashboard', methods=['GET'])
@doctor_required
def dashboard():
    doctor = get_current_doctor()
    if not doctor:
        return jsonify({'msg': 'Doctor profile not found'}), 404

    appointments = Appointment.query.filter_by(
        doctor_id=doctor.id, 
        status='booked'
    ).order_by(Appointment.appointment_datetime.asc()).all()

    return jsonify([{
        "id": appt.id,
        "patient_id": appt.patient_id,
        "patient_name": appt.patient_profile.user.name if (appt.patient_profile and appt.patient_profile.user) else "Unknown",
        "date": appt.appointment_datetime.strftime('%Y-%m-%d'),
        "time": appt.appointment_datetime.strftime('%H:%M'),
        "status": appt.status
    } for appt in appointments])

# Update Appointment Status
@doctor_bp.route('/api/doctor/appointment/<int:appointment_id>/status', methods=['PUT'])
@doctor_required
def update_appointment_status(appointment_id):
    data = request.get_json()
    new_status = data.get('status')
    if new_status not in ['in_progress', 'completed', 'cancelled']:
        return jsonify({'msg': 'Invalid status'}), 400
    
    appt = Appointment.query.get_or_404(appointment_id)
    
    # Authorization check
    doctor = get_current_doctor()
    if appt.doctor_id != doctor.id:
        return jsonify({'msg': 'Unauthorized'}), 403
    
    if new_status == 'in_progress':
        appt.start()
    elif new_status == 'completed':
        appt.complete()
    elif new_status == 'cancelled':
        appt.cancel()
    
    db.session.commit()
    return jsonify({'msg': f'Appointment updated to {new_status}'})

# Add/Update Treatment
@doctor_bp.route('/api/doctor/appointment/<int:appointment_id>/treatment', methods=['POST', 'PUT'])
@doctor_required
def update_treatment(appointment_id):
    doctor = get_current_doctor()
    
    appt = Appointment.query.filter_by(id=appointment_id, doctor_id=doctor.id).first_or_404()
    
    data = request.get_json()
    ist = pytz.timezone('Asia/Kolkata')
    treatment = Treatment.query.filter_by(appointment_id=appointment_id).first()

    if not treatment:
        treatment = Treatment(
            appointment_id=appointment_id,
            diagnosis=data.get('diagnosis'),
            prescription=data.get('prescription'),
            notes=data.get('notes'),
            treatment_date=datetime.now(ist).date() if 'ist' in locals() else datetime.now().date(),
            follow_up_required=data.get('follow_up_required', False),
            follow_up_date=datetime.fromisoformat(data['follow_up_date']).date() if data.get('follow_up_date') else None
        )
        db.session.add(treatment)
        msg = 'Treatment record added'
    else:
        treatment.diagnosis = data.get('diagnosis', treatment.diagnosis)
        treatment.prescription = data.get('prescription', treatment.prescription)
        treatment.notes = data.get('notes', treatment.notes)
        if 'follow_up_required' in data:
            treatment.follow_up_required = data['follow_up_required']
        if 'follow_up_date' in data:
            treatment.follow_up_date = datetime.fromisoformat(data['follow_up_date']).date() if data['follow_up_date'] else None
        msg = 'Treatment record updated'

    db.session.commit()
    return jsonify({'msg': msg}), (201 if msg == 'Treatment record added' else 200)

# Manage Availability
@doctor_bp.route('/api/doctor/availability', methods=['GET', 'POST', 'PUT'])
@doctor_required
def manage_availability():
    doctor = get_current_doctor()

    # GET: Load saved availability
    if request.method == 'GET':
        return jsonify(doctor.availability or []), 200

    # POST/PUT: Save availability
    data = request.get_json()
    
    if 'availability' not in data:
        return jsonify({'msg': 'No availability data provided'}), 400
    
    availability_data = data.get('availability')
    
    # Validate structure (list of objects with 'date' and 'slots')
    if not isinstance(availability_data, list):
        return jsonify({'msg': 'Availability must be a list'}), 400
    
    # Optional: Validate each day has required fields
    for day_entry in availability_data:
        if not isinstance(day_entry, dict) or 'date' not in day_entry or 'slots' not in day_entry:
            return jsonify({'msg': 'Each day must have "date" and "slots" fields'}), 400
        if not isinstance(day_entry['slots'], list):
            return jsonify({'msg': 'Slots must be a list'}), 400
    
    # Update availability
    doctor.availability = availability_data
    db.session.commit()
    
    return jsonify({'msg': 'Availability updated successfully', 'days_updated': len(availability_data)}), 200

# Assigned Patients
@doctor_bp.route('/api/doctor/patients', methods=['GET'])
@doctor_required
def assigned_patients():
    doctor = get_current_doctor()
    
    appointments = Appointment.query.filter_by(doctor_id=doctor.id).all()
    
    unique_patients = {}
    for appt in appointments:
        patient_user = appt.patient_profile.user if appt.patient_profile else None
        if patient_user:
            unique_patients[patient_user.id] = {
                "id": patient_user.id,
                "name": patient_user.name,
                "email": patient_user.email,
                "mobile": patient_user.mobile
            }

    return jsonify(list(unique_patients.values()))

# Patient Medical History
@doctor_bp.route('/api/doctor/patient/<int:patient_id>/history', methods=['GET'])
@doctor_required
def patient_history(patient_id):
    # Fetch all appointments for this patient
    appts = Appointment.query.filter_by(patient_id=patient_id)\
        .order_by(Appointment.appointment_datetime.desc()).all()
    
    results = []
    for appt in appts:
        treatment = appt.treatments.first() if appt.treatments else None

        results.append({
            'appointment_id': appt.id,
            'date': appt.appointment_datetime.strftime('%Y-%m-%d'),
            'status': appt.status,
            'diagnosis': treatment.diagnosis if treatment else 'No Diagnosis',
            'prescription': treatment.prescription if treatment else '-'
        })
    return jsonify(results)

# Doctor's Appointment History
@doctor_bp.route('/api/doctor/history', methods=['GET'])
@doctor_required
def appointment_history():
    doctor = get_current_doctor()
    
    appts = Appointment.query.filter_by(doctor_id=doctor.id)\
        .order_by(Appointment.appointment_datetime.desc()).all()
    
    results = []
    for appt in appts:
        pat_name = appt.patient_profile.user.name if appt.patient_profile else "Unknown"
        treatment = appt.treatments.first() if appt.treatments else None

        results.append({
            'appointment_id': appt.id,
            'patient_name': pat_name,
            'date': appt.appointment_datetime.strftime('%Y-%m-%d'),
            'time': appt.appointment_datetime.strftime('%H:%M'),
            'status': appt.status,
            'diagnosis': treatment.diagnosis if treatment else '',
            'prescription': treatment.prescription if treatment else ''
        })
    return jsonify(results)

# Today's Patients
@doctor_bp.route('/api/doctor/today-patients', methods=['GET'])
@doctor_required
def today_patients():
    doctor = get_current_doctor()
    ist = pytz.timezone('Asia/Kolkata')
    today_start = datetime.now(ist).replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = today_start.replace(hour=23, minute=59, second=59, microsecond=999999)
    
    appts = Appointment.query.filter(
        Appointment.doctor_id == doctor.id,
        Appointment.appointment_datetime.between(today_start, today_end),
        Appointment.status.in_(['booked', 'in_progress'])
    ).all()
    
    unique_patients = {}
    for appt in appts:
        patient = appt.patient_profile.user if appt.patient_profile else None
        if patient:
            unique_patients[patient.id] = {
                "id": patient.id,
                "name": patient.name,
                "email": patient.email,
                "mobile": patient.mobile
            }
    
    return jsonify(list(unique_patients.values()))

# Doctor Profile
@doctor_bp.route('/api/doctor/profile', methods=['GET'])
@doctor_required
def profile():
    doctor = get_current_doctor()
    return jsonify({
        'name': doctor.user.name,
        'specialization': doctor.specialization,
        'experience_years': doctor.experience_years
    })