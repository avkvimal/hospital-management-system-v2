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
        token = request.headers.get("Authorization", None)
        
        # 1. Check if token exists
        if not token:
            print("Access Denied: No Token Provided") # Debug Print
            return jsonify({'msg': 'Missing token'}), 401
        
        # 2. Clean Token (Remove 'Bearer ' if present)
        if token.startswith('Bearer '):
            token = token.split(" ")[1]

        try:
            # 3. Decode Token
            payload = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
            
            # 4. Check Role
            if payload['role'] != 'admin':
                print(f"Access Denied: Role is {payload['role']}, expected 'admin'") # Debug Print
                return jsonify({'msg': 'Unauthorized: Admins only'}), 403
                
        except jwt.ExpiredSignatureError:
            print("Access Denied: Token Expired")
            return jsonify({'msg': 'Token has expired'}), 401
        except jwt.InvalidTokenError as e:
            print(f"Access Denied: Invalid Token - {str(e)}")
            print(f"Received Token: {token}") # Print the token to check format
            return jsonify({'msg': 'Invalid token'}), 401
        except Exception as e:
            print(f"Access Denied: Server Error - {str(e)}")
            return jsonify({'msg': 'Token Error', 'error': str(e)}), 401
            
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

# backend/routes/admin_routes.py

@admin_bp.route('/api/admin/doctor', methods=['POST'])
@admin_required
def add_doctor():
    data = request.get_json()
    
    # Debug: See exactly what frontend sends
    print("Received doctor data:", data)

    # Required fields
    required = ['username', 'password', 'name', 'email', 'mobile', 'doctor_code', 'specialization', 'department_id']
    if not all(k in data for k in required):
        return jsonify({'msg': 'All fields are required'}), 400

    # === UNIQUENESS CHECKS ===
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'msg': 'Username already taken'}), 400
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'msg': 'Email already registered'}), 400
    if User.query.filter_by(mobile=data['mobile']).first():
        return jsonify({'msg': 'Mobile number already in use'}), 400

    # === DEPARTMENT VALIDATION + Convert to Integer! ===
    try:
        dept_id = int(data['department_id'])  # ← THIS WAS THE MAIN BUG
        department = Department.query.get(dept_id)
        if not department:
            return jsonify({'msg': f'Department ID {dept_id} not found'}), 400
    except (ValueError, TypeError):
        return jsonify({'msg': 'Department ID must be a valid number'}), 400

    # Hash password
    hashed_pw = generate_password_hash(data['password'])

    try:
        # 1. Create User
        user = User(
            username=data['username'],
            name=data['name'],
            email=data['email'],
            mobile=data['mobile'],
            password_hash=hashed_pw,
            pin_code=data.get('pin_code', '000000'),
            address=data.get('address', ''),
            role='doctor'
        )
        db.session.add(user)
        db.session.flush()  # Get user.id

        # 2. Create Doctor Profile
        doctor = Doctor(
            user_id=user.id,
            doctor_code=data['doctor_code'].upper(),
            department_id=dept_id,  # Now it's a proper integer
            specialization=data['specialization'],
            consultation_fee=float(data.get('consultation_fee', 800)),
            experience_years=int(data.get('experience_years', 0)),
            qualifications=data.get('qualifications', '')
        )
        db.session.add(doctor)
        db.session.commit()

        return jsonify({
            'msg': 'Doctor added successfully!',
            'doctor': {
                'id': doctor.id,
                'name': user.name,
                'doctor_code': doctor.doctor_code,
                'specialization': doctor.specialization
            }
        }), 201

    except Exception as e:
        db.session.rollback()
        print(f"Error adding doctor: {str(e)}")
        return jsonify({'msg': 'Failed to add doctor', 'error': str(e)}), 500
# Edit Doctor
@admin_bp.route('/api/admin/doctor/<int:doctor_id>', methods=['PUT'])
@admin_required
def update_doctor(doctor_id):
    doctor = Doctor.query.get_or_404(doctor_id)
    user = User.query.get(doctor.user_id)
    data = request.get_json()

    # Update User fields
    user.name = data.get('name', user.name)
    user.mobile = data.get('mobile', user.mobile)
    user.email = data.get('email', user.email)

    doctor.specialization = data.get('specialization', doctor.specialization)
    doctor.experience_years = data.get('experience_years', doctor.experience_years)
    doctor.consultation_fee = data.get('consultation_fee', doctor.consultation_fee)
    
    db.session.commit()
    return jsonify({'msg': 'Doctor updated successfully'}), 200

# Edit Patient
@admin_bp.route('/api/admin/patient/<int:id>', methods=['PUT'])
@admin_required
def update_patient(id):
    from models.patient import PatientProfile
    patient_profile = PatientProfile.query.get_or_404(id)
    user = User.query.get(patient_profile.user_id)
    data = request.get_json()

    user.name = data.get('name', user.name)
    user.mobile = data.get('mobile', user.mobile)
    user.email = data.get('email', user.email)
    
    db.session.commit()
    return jsonify({'msg': 'Patient updated successfully'})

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

@admin_bp.route('/api/admin/patient/<int:id>', methods=['DELETE'])
@admin_required
def remove_patient(id):
    # Assuming ID passed is PatientProfile ID
    from models.patient import PatientProfile
    profile = PatientProfile.query.get_or_404(id)
    user = User.query.get(profile.user_id)
    db.session.delete(profile)
    db.session.delete(user)
    db.session.commit()
    return jsonify({'msg': 'Deleted'})

# Search Doctor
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
            "user_id": d.user_id,
            "name": d.user.name, 
            "mobile": d.user.mobile,
            "email": d.user.email,
            "code": d.doctor_code, 
            "specialization": d.specialization,
            "consultation_fee": d.consultation_fee,
            "is_blacklisted": d.user.is_blacklisted
        } for d in doctors])

# Search Patient
@admin_bp.route('/api/admin/patients/search', methods=['GET'])
@admin_required
def search_patients():
    q = request.args.get('q', '')
    # Join with PatientProfile to get the correct ID reference
    from models.patient import PatientProfile
    query = PatientProfile.query.join(User)
    
    if q:
        query = query.filter((User.name.ilike(f"%{q}%")) | (User.mobile.ilike(f"%{q}%")))
        
    patients = query.all()
    return jsonify([{
        "id": p.id, # Patient Profile ID
        "user_id": p.user_id, # User ID for blacklist
        "name": p.user.name, 
        "email": p.user.email, 
        "mobile": p.user.mobile,
        "is_blacklisted": p.user.is_blacklisted
    } for p in patients])

# Appointment History
@admin_bp.route('/api/admin/appointments/history', methods=['GET'])
@admin_required
def appointments_history():
    # Use 'appointment_datetime' based on our model
    appts = Appointment.query.order_by(Appointment.appointment_datetime.desc()).all()
    results = []
    
    for appt in appts:
        doc_name = appt.doctor.user.name if (appt.doctor and appt.doctor.user) else "Unknown"
        pat_name = appt.patient_profile.user.name if (appt.patient_profile and appt.patient_profile.user) else "Unknown" # Or appt.patient if linked to User directly
        dept_name = appt.doctor.department.name if (appt.doctor and appt.doctor.department) else "General"
        treatment = appt.treatments[0] if appt.treatments else None
        pat_id = appt.patient_profile.id if appt.patient_profile else None

        results.append({
            'appointment_id': appt.id,
            'appointment_code': appt.appointment_code,
            'department': dept_name,
            'patient_id': pat_id,
            'patient_name': pat_name,
            'doctor_name': doc_name,
            'department': dept_name,
            'date': appt.appointment_datetime.strftime("%Y-%m-%d"),
            'time': appt.appointment_datetime.strftime("%H:%M"),
            'status': appt.status,
            'diagnosis': treatment.diagnosis if treatment else '',
            'prescription': treatment.prescription if treatment else ''
        })
    return jsonify(results)

# TOGGLE BLACKLIST (BLOCK/UNBLOCK
@admin_bp.route('/api/admin/user/<int:user_id>/blacklist', methods=['PUT'])
@admin_required
def toggle_blacklist(user_id):
    user = User.query.get_or_404(user_id)
    user.is_blacklisted = not user.is_blacklisted # Toggle True/False
    db.session.commit()
    status = "blocked" if user.is_blacklisted else "active"
    return jsonify({'msg': f'User is now {status}', 'is_blacklisted': user.is_blacklisted})

@admin_bp.route('/api/admin/patient/<int:patient_id>/history', methods=['GET'])
@admin_required
def get_patient_history(patient_id):
    # Fetch appointments for this specific patient
    # Note: patient_id here refers to the PatientProfile ID based on your frontend logic
    appts = Appointment.query.filter_by(patient_id=patient_id).order_by(Appointment.appointment_datetime.desc()).all()
    
    history = []
    visit_counter = len(appts)
    for appt in appts:
        treatment = appt.treatments[0] if appt.treatments else None
        # Default values if treatment is missing
        diagnosis = 'Pending'
        prescription = 'Pending'
        medicines = 'Pending'
        tests_done = 'None'
        visit_type = 'In-person' # Default based on wireframe

        if treatment:
            diagnosis = treatment.diagnosis
            prescription = treatment.prescription
            medicines = treatment.prescription 
            
            notes = treatment.notes or ""
            if "ECG" in notes:
                tests_done = "ECG"
            if "Blood" in notes:
                tests_done = "Blood Test"
            
            # You can also just return the raw notes if you prefer
        
        history.append({
            'visit_no': visit_counter, # 1, 2, 3...
            'visit_type': visit_type,
            'tests_done': tests_done,
            'date': appt.appointment_datetime.strftime("%Y-%m-%d"),
            'diagnosis': diagnosis,
            'prescription': prescription,
            'medicines': medicines,
            'status': appt.status
        })
        visit_counter -= 1 # Decrement to show history in reverse order (3, 2, 1) OR logic based on sort
    
    return jsonify(history)