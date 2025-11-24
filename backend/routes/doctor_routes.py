from flask import Blueprint, request, jsonify
from functools import wraps
from datetime import datetime, timezone
import jwt

from config import Config
from controllers.extensions import db

#Import models
from models import User, Doctor, Appointment, Treatment

doctor_bp = Blueprint('doctor_bp', __name__)

def doctor_required(fn):
    @wraps(fn)
    def decorated(*args, **kwargs):
        token = request.headers.get("Authorization")
        if not token:
            return jsonify({'msg': 'Missing token'}), 401
        try:
            payload = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
            if payload['role'] != 'doctor':
                return jsonify({'msg': 'Unauthorized access'}), 403
            
            # Store user_id in request for the helper function to use
            request.current_user_id = payload['sub']
            
        except Exception:
            return jsonify({'msg': 'Invalid token'}), 401
        return fn(*args, **kwargs)
    return decorated

def get_current_doctor():
    """Helper to find the Doctor profile of the currently logged-in user"""
    # Find the User ID from the Token
    user_id = getattr(request, 'current_user_id', None)
    
    # Find the Doctor linked to this User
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
        "patient_name": appt.patient_profile.user.name if appt.patient_profile else "Unknown",
        "date": appt.appointment_datetime.strftime('%Y-%m-%d'),
        "time": appt.appointment_datetime.strftime('%H:%M'),
        "status": appt.status
    } for appt in appointments])

# Update Status (Complete/Cancel)
@doctor_bp.route('/api/doctor/appointment/<int:appointment_id>/status', methods=['PUT'])
@doctor_required
def update_appointment_status(appointment_id):
    doctor = get_current_doctor()
    data = request.get_json()
    
    # Security: Ensure this appointment belongs to this doctor
    appt = Appointment.query.filter_by(id=appointment_id, doctor_id=doctor.id).first_or_404()

    new_status = data.get('status')
    if new_status == 'completed':
        appt.complete() # Uses the method we wrote in Appointment model
    elif new_status == 'cancelled':
        appt.cancel()
    else:
        return jsonify({'msg': 'Invalid status'}), 400

    return jsonify({'msg': f'Appointment {new_status}'}), 200

# Add/Update Treatment
@doctor_bp.route('/api/doctor/appointment/<int:appointment_id>/treatment', methods=['POST', 'PUT'])
@doctor_required
def update_treatment(appointment_id):
    doctor = get_current_doctor()
    
    # Security Check
    appt = Appointment.query.filter_by(id=appointment_id, doctor_id=doctor.id).first_or_404()
    
    data = request.get_json()
    
    # Check if treatment already exists
    treatment = Treatment.query.filter_by(appointment_id=appointment_id).first()

    if not treatment:
        # Create New
        treatment = Treatment(
            appointment_id=appointment_id,
            diagnosis=data.get('diagnosis'),
            prescription=data.get('prescription'),
            notes=data.get('notes')
        )
        db.session.add(treatment)
        msg = 'Treatment record added'
    else:
        # Update Existing
        treatment.diagnosis = data.get('diagnosis', treatment.diagnosis)
        treatment.prescription = data.get('prescription', treatment.prescription)
        treatment.notes = data.get('notes', treatment.notes)
        msg = 'Treatment record updated'

    db.session.commit()
    return jsonify({'msg': msg}), (201 if msg == 'Treatment record added' else 200)

# Availability & Patients
@doctor_bp.route('/api/doctor/availability', methods=['PUT'])
@doctor_required
def set_availability():
    doctor = get_current_doctor() # Securely get ID from token
    
    is_available = request.json.get('is_available')
    doctor.is_available = bool(is_available)
    db.session.commit()
    return jsonify({'msg': 'Availability updated', 'current_status': doctor.is_available})

@doctor_bp.route('/api/doctor/patients', methods=['GET'])
@doctor_required
def assigned_patients():
    doctor = get_current_doctor()
    
    appointments = Appointment.query.filter_by(doctor_id=doctor.id).all()
    
    # Use a set to ensure unique patients
    unique_patients = {}
    for appt in appointments:
        patient_user = User.query.get(appt.patient_id) 
        if patient_user:
            unique_patients[patient_user.id] = {
                "id": patient_user.id,
                "name": patient_user.name,
                "email": patient_user.email,
                "mobile": patient_user.mobile
            }

    return jsonify(list(unique_patients.values()))

@doctor_bp.route('/api/doctor/history', methods=['GET'])
@doctor_required
def appointment_history():
    doctor = get_current_doctor()
    
    appts = Appointment.query.filter_by(doctor_id=doctor.id)\
        .order_by(Appointment.appointment_datetime.desc()).all()
    
    results = []
    for appt in appts:
        # Safe navigation for relationships
        pat_name = appt.patient_profile.user.name if appt.patient_profile else "Unknown"
        
        # Check for treatments (list access based on model)
        treatment = appt.treatments[0] if appt.treatments else None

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