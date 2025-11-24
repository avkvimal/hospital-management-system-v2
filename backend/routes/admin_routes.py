from flask import Blueprint, request, jsonify, Response
import jwt
import csv
from functools import wraps
from datetime import datetime
from werkzeug.security import generate_password_hash

from config import Config
from controllers.extensions import db

# Importing Models
from models import User, Doctor, Department, Appointment, Treatment

admin_bp = Blueprint('admin_bp', __name__)

def admin_required(fn):
    @wraps(fn)
    def decorated(*args, **kwargs):
        token = request.headers.get("Authorization", None) # FIXED: Removed extra '
        if not token:
            return jsonify({'msg': 'Missing token'}), 401
        try:
            payload = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
            if payload['role'] != 'admin':
                return jsonify({'msg': 'Unauthorized'}), 403
        except Exception as e:
            return jsonify({'msg': 'Invalid token', 'error': str(e)}), 401
        return fn(*args, **kwargs)
    return decorated

# Admin Dashboard Stats
@admin_bp.route('/api/admin/dashboard', methods=['GET'])
@admin_required
def dashboard():
    total_doctors = Doctor.query.count()
    total_patients = User.query.filter_by(role='patient').count()
    total_appointments = Appointment.query.count()
    return jsonify({
        "total_doctors": total_doctors,
        "total_patients": total_patients,
        "total_appointments": total_appointments
    })

@admin_bp.route('/api/admin/doctor', methods=['POST'])
@admin_required
def add_doctor():
    data = request.get_json()
    
    # Check if username exists
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'msg': 'Username already taken'}), 400

    # HASHING THE PASSWORD
    hashed_pw = generate_password_hash(data['password']) 

    try:
        # Create User entry
        user = User(
            username=data['username'],
            name=data['name'],
            mobile=data['mobile'],
            email=data['email'],
            password_hash=hashed_pw,
            address=data.get('address'),
            pin_code=data.get('pin_code'),
            role='doctor'
        )
        db.session.add(user)
        db.session.flush() # Get ID before commit

        # Create Doctor Profile
        doctor = Doctor(
            doctor_code=data['doctor_code'],
            user_id=user.id,
            department_id=data['department_id'],
            specialization=data['specialization'],
            qualifications=data.get('qualifications'),
            experience_years=data.get('experience_years', 0),
            consultation_fee=data.get('consultation_fee', 0.0)
        )
        db.session.add(doctor)
        db.session.commit()
        return jsonify({'msg': 'Doctor added successfully'}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'msg': 'Error adding doctor', 'error': str(e)}), 500

# Update Doctor
@admin_bp.route('/api/admin/doctor/<int:doctor_id>', methods=['PUT'])
@admin_required
def update_doctor(doctor_id):
    doctor = Doctor.query.get_or_404(doctor_id)
    data = request.get_json()
    
    doctor.specialization = data.get('specialization', doctor.specialization)
    doctor.experience_years = data.get('experience_years', doctor.experience_years)
    doctor.consultation_fee = data.get('consultation_fee', doctor.consultation_fee)
    
    db.session.commit()
    return jsonify({'msg': 'Doctor updated'}), 200

# Remove Doctor
@admin_bp.route('/api/admin/doctor/<int:doctor_id>', methods=['DELETE'])
@admin_required
def remove_doctor(doctor_id):
    doctor = Doctor.query.get_or_404(doctor_id)
    user = User.query.get(doctor.user_id)
    
    try:
        db.session.delete(doctor)
        if user:
            db.session.delete(user)
        db.session.commit()
        return jsonify({'msg': 'Doctor removed'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'msg': 'Cannot delete doctor (likely has active appointments)'}), 400

@admin_bp.route('/api/admin/doctors/search', methods=['GET'])
@admin_required
def search_doctors():
    q = request.args.get('q', '')
    # Joining Doctor and User to search by Name OR Doctor Code
    doctors = Doctor.query.join(User).filter(
        (User.name.ilike(f"%{q}%")) | 
        (Doctor.doctor_code.ilike(f"%{q}%")) |
        (Doctor.specialization.ilike(f"%{q}%"))
    ).all()
    
    return jsonify([{
        "id": d.id, 
        "name": d.user.name, 
        "code": d.doctor_code, 
        "specialization": d.specialization
    } for d in doctors])

@admin_bp.route('/api/admin/appointments/history', methods=['GET'])
@admin_required
def appointments_history():
    # Use 'appointment_datetime' based on our model
    appts = Appointment.query.order_by(Appointment.appointment_datetime.desc()).all()
    results = []
    
    for appt in appts:
        doc_name = appt.doctor.user.name if (appt.doctor and appt.doctor.user) else "Unknown"
        pat_name = appt.patient_profile.user.name if (appt.patient_profile and appt.patient_profile.user) else "Unknown" # Or appt.patient if linked to User directly

        # Check for treatments (list vs single item)
        treatment = appt.treatments[0] if appt.treatments else None
        
        results.append({
            'appointment_id': appt.id,
            'appointment_code': appt.appointment_code,
            'patient_name': pat_name,
            'doctor_name': doc_name,
            'date': appt.appointment_datetime.strftime("%Y-%m-%d"),
            'time': appt.appointment_datetime.strftime("%H:%M"),
            'status': appt.status,
            'diagnosis': treatment.diagnosis if treatment else '',
            'prescription': treatment.prescription if treatment else ''
        })
    return jsonify(results)