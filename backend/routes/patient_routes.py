from flask import Blueprint, request, jsonify
from functools import wraps
from datetime import datetime
import uuid
import jwt

from config import Config
from controllers.extensions import db

from models import User, Doctor, Department, Appointment, Treatment, PatientProfile

patient_bp = Blueprint('patient_bp', __name__)

def patient_required(fn):
    @wraps(fn)
    def decorated(*args, **kwargs):
        token = request.headers.get("Authorization")
        if not token:
            return jsonify({'msg': 'Missing token'}), 401
        try:
            payload = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
            if payload['role'] != 'patient':
                return jsonify({'msg': 'Unauthorized'}), 403
            
            request.current_user_id = payload['sub']
        except Exception:
            return jsonify({'msg': 'Invalid token'}), 401
        return fn(*args, **kwargs)
    return decorated

# Patient Dashboard
@patient_bp.route('/api/patient/dashboard', methods=['GET'])
@patient_required
def dashboard():
    user_id = request.current_user_id  # Secure ID
    
    # Get Appointments
    appointments = Appointment.query.filter_by(patient_id=user_id)\
        .order_by(Appointment.appointment_datetime.asc()).all()
    
    # Get Departments (for dropdowns)
    depts = Department.query.all()
    
    appt_list = []
    for a in appointments:
        # Use relationships to get doctor name without extra queries
        doc_name = a.doctor.user.name if (a.doctor and a.doctor.user) else "Unknown"
        dept_name = a.doctor.department.name if (a.doctor and a.doctor.department) else "Unknown"
        
        appt_list.append({
            "id": a.id,
            "doctor_name": doc_name,
            "department": dept_name,
            "date": a.appointment_datetime.strftime("%Y-%m-%d"),
            "time": a.appointment_datetime.strftime("%H:%M"),
            "status": a.status
        })

    return jsonify({
        'departments': [{"id": d.id, "name": d.name} for d in depts],
        'appointments': appt_list
    })


# Search Doctors (Optimized)

@patient_bp.route('/api/patient/doctors/search', methods=['GET'])
@patient_required
def search_doctors():
    q = request.args.get('q', '')
    department_id = request.args.get('department_id')
    
    query = Doctor.query.join(User) # Join User to search by Name
    
    if department_id:
        query = query.filter(Doctor.department_id == department_id)
    
    if q:
        query = query.filter(
            (User.name.ilike(f"%{q}%")) |
            (Doctor.specialization.ilike(f"%{q}%"))
        )
    
    doctors = query.all()
    return jsonify([{
        "id": d.id,
        "name": d.user.name, # Now we have the name!
        "specialization": d.specialization,
        "is_available": d.is_available,
        "consultation_fee": d.consultation_fee
    } for d in doctors])


# Book Appointment (Date Fix)

@patient_bp.route('/api/patient/appointment', methods=['POST'])
@patient_required
def book_appointment():
    data = request.get_json()
    user_id = request.current_user_id
    
    patient_profile = PatientProfile.query.filter_by(user_id=user_id).first()
    if not patient_profile:
        return jsonify({'msg': 'Patient profile not found'}), 404

    doctor_id = data.get('doctor_id')
    
    # Expecting ISO format "2023-10-30T10:30:00"
    date_str = data.get('appointment_datetime') 
    
    try:
        # Parse string to datetime object
        appt_datetime = datetime.fromisoformat(date_str)
    except ValueError:
        return jsonify({'msg': 'Invalid date format. Use ISO format.'}), 400

    # Conflict Check
    if Appointment.has_conflict(doctor_id, appt_datetime):
        return jsonify({'msg': 'This time slot is already booked.'}), 400

    # Generate a random code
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
    db.session.commit()
    return jsonify({'msg': 'Appointment booked successfully', 'id': appointment.id})


# Cancel Appointment
@patient_bp.route('/api/patient/appointment/<int:appointment_id>/cancel', methods=['PUT'])
@patient_required
def cancel_appointment(appointment_id):
    user_id = request.current_user_id
    
    # Security: Ensure patient owns this appointment
    appt = Appointment.query.filter_by(id=appointment_id, patient_id=user_id).first_or_404()
    
    appt.cancel() # Uses model method
    return jsonify({'msg': 'Appointment cancelled'})


# Medical History
@patient_bp.route('/api/patient/history', methods=['GET'])
@patient_required
def appointment_history():
    user_id = request.current_user_id
    
    appts = Appointment.query.filter_by(patient_id=user_id)\
        .order_by(Appointment.appointment_datetime.desc()).all()
        
    results = []
    for appt in appts:
        doc_name = appt.doctor.user.name if appt.doctor else "Unknown"
        
        # Safe access to treatment
        treatment = appt.treatments[0] if appt.treatments else None
        
        results.append({
            'id': appt.id,
            'doctor': doc_name,
            'date': appt.appointment_datetime.strftime("%Y-%m-%d"),
            'status': appt.status,
            'diagnosis': treatment.diagnosis if treatment else '',
            'prescription': treatment.prescription if treatment else '',
            'notes': treatment.notes if treatment else ''
        })
    return jsonify(results)