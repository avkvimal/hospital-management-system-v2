from flask import Blueprint, request, jsonify, current_app, make_response
from datetime import datetime
from werkzeug.security import generate_password_hash
import logging
from sqlalchemy import text
import csv
from io import StringIO

from config import Config
from controllers.extensions import db, cache
from utils.auth_helpers import token_required, role_required

# Importing Models
from models import User, Doctor, Department, Appointment, Treatment

logger = logging.getLogger(__name__)
admin_bp = Blueprint('admin_bp', __name__)

# DASHBOARD & STATS
@admin_bp.route('/api/admin/dashboard', methods=['GET'])
@token_required
@role_required('admin')
def dashboard(current_user):
    total_doctors = Doctor.query.count()
    total_patients = User.query.filter_by(role='patient').count()
    total_appointments = Appointment.query.count()
    return jsonify({
        "total_doctors": total_doctors,
        "total_patients": total_patients,
        "total_appointments": total_appointments
    })

# DOCTOR MANAGEMENT
@admin_bp.route('/api/admin/doctor', methods=['POST'])
@token_required
@role_required('admin')
def add_doctor(current_user):
    data = request.get_json()
    
    required = ['username', 'password', 'name', 'email', 'mobile', 'doctor_code', 'specialization', 'department_id']
    if not all(k in data for k in required):
        return jsonify({'msg': 'All fields are required'}), 400

    if User.query.filter_by(username=data['username']).first():
        return jsonify({'msg': 'Username already taken'}), 400
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'msg': 'Email already registered'}), 400
    if User.query.filter_by(mobile=data['mobile']).first():
        return jsonify({'msg': 'Mobile number already in use'}), 400

    try:
        dept_id = int(data['department_id'])
        department = Department.query.get(dept_id)
        if not department:
            return jsonify({'msg': f'Department ID {dept_id} not found'}), 400
    except (ValueError, TypeError):
        return jsonify({'msg': 'Department ID must be a valid number'}), 400

    hashed_pw = generate_password_hash(data['password'])

    try:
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
        db.session.flush()

        doctor = Doctor(
            user_id=user.id,
            doctor_code=data['doctor_code'].upper(),
            department_id=dept_id,
            specialization=data['specialization'],
            consultation_fee=float(data.get('consultation_fee', 800)),
            experience_years=int(data.get('experience_years', 0)),
            qualifications=data.get('qualifications', '')
        )
        db.session.add(doctor)
        db.session.commit()

        cache = current_app.extensions.get('cache')
        if cache:
            cache.delete_memoized(search_doctors)
            logger.info("Cache cleared after adding doctor")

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
        return jsonify({'msg': 'Failed to add doctor', 'error': str(e)}), 500

@admin_bp.route('/api/admin/doctor/<int:doctor_id>', methods=['PUT'])
@token_required
@role_required('admin')
def update_doctor(current_user, doctor_id):
    try:
        doctor = Doctor.query.get_or_404(doctor_id)
        user = User.query.get(doctor.user_id)
        data = request.get_json()

        # Update user fields
        if 'name' in data:
            user.name = data['name']
        if 'mobile' in data:
            user.mobile = data['mobile']
        if 'email' in data:
            user.email = data['email']
        
        # Update doctor fields
        if 'specialization' in data:
            doctor.specialization = data['specialization']
        if 'experience_years' in data:
            doctor.experience_years = int(data['experience_years'])
        if 'consultation_fee' in data:
            doctor.consultation_fee = float(data['consultation_fee'])
        
        db.session.commit()
        
        return jsonify({'msg': 'Doctor updated successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'msg': 'Update failed', 'error': str(e)}), 500

@admin_bp.route('/api/admin/doctor/<int:doctor_id>', methods=['DELETE'])
@token_required
@role_required('admin')
def remove_doctor(current_user, doctor_id):
    try:
        doctor = Doctor.query.get_or_404(doctor_id)
        user = User.query.get(doctor.user_id)
        
        # Delete in correct order: doctor first, then user
        db.session.delete(doctor)
        db.session.flush()  # Force delete doctor first
        
        if user:
            db.session.delete(user)
        
        db.session.commit()
        
        return jsonify({'msg': 'Doctor removed successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        error_msg = str(e)
        if 'FOREIGN KEY constraint failed' in error_msg:
            return jsonify({'msg': 'Cannot delete doctor with active appointments'}), 400
        return jsonify({'msg': 'Delete failed', 'error': error_msg}), 500

@admin_bp.route('/api/admin/doctors/search', methods=['GET'])
@token_required
@role_required('admin')
def search_doctors(current_user):
    q = request.args.get('q', '')
    
    # Direct database query
    doctors = Doctor.query.join(User).filter(
        (User.name.ilike(f"%{q}%")) | 
        (Doctor.doctor_code.ilike(f"%{q}%")) |
        (Doctor.specialization.ilike(f"%{q}%"))
    ).all()
    
    result = [{
        "id": d.id, 
        "user_id": d.user_id,
        "name": d.user.name, 
        "mobile": d.user.mobile,
        "email": d.user.email,
        "code": d.doctor_code, 
        "specialization": d.specialization,
        "consultation_fee": d.consultation_fee,
        "is_blacklisted": d.user.is_blacklisted
    } for d in doctors]
    
    return jsonify(result)

# PATIENT MANAGEMENT
@admin_bp.route('/api/admin/patient/<int:id>', methods=['PUT'])
@token_required
@role_required('admin')
def update_patient(current_user, id):
    try:
        from models.patient import PatientProfile
        patient_profile = PatientProfile.query.get_or_404(id)
        user = User.query.get(patient_profile.user_id)
        data = request.get_json()

        # Update only provided fields
        if 'name' in data:
            user.name = data['name']
        if 'mobile' in data:
            user.mobile = data['mobile']
        if 'email' in data:
            user.email = data['email']
        
        db.session.commit()
        
        return jsonify({'msg': 'Patient updated successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'msg': 'Update failed', 'error': str(e)}), 500

@admin_bp.route('/api/admin/patient/<int:id>', methods=['DELETE'])
@token_required
@role_required('admin')
def remove_patient(current_user, id):
    try:
        from models.patient import PatientProfile
        profile = PatientProfile.query.get_or_404(id)
        user = User.query.get(profile.user_id)
        
        # Delete in correct order
        db.session.delete(profile)
        db.session.flush()
        
        if user:
            db.session.delete(user)
        
        db.session.commit()
        
        return jsonify({'msg': 'Patient deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        error_msg = str(e)
        if 'FOREIGN KEY constraint failed' in error_msg:
            return jsonify({'msg': 'Cannot delete patient with active appointments'}), 400
        return jsonify({'msg': 'Delete failed', 'error': error_msg}), 500

@admin_bp.route('/api/admin/patients/search', methods=['GET'])
@token_required
@role_required('admin')
def search_patients(current_user):
    q = request.args.get('q', '')
    
    # Direct database query
    from models.patient import PatientProfile
    query = PatientProfile.query.join(User)
    
    if q:
        query = query.filter((User.name.ilike(f"%{q}%")) | (User.mobile.ilike(f"%{q}%")))
        
    patients = query.all()
    result = [{
        "id": p.id,
        "user_id": p.user_id,
        "name": p.user.name, 
        "email": p.user.email, 
        "mobile": p.user.mobile,
        "is_blacklisted": p.user.is_blacklisted
    } for p in patients]
    
    return jsonify(result)

@admin_bp.route('/api/admin/patient/<int:patient_id>/history', methods=['GET'])
@token_required
@role_required('admin')
def get_patient_history(current_user, patient_id):
    appts = Appointment.query.filter_by(patient_id=patient_id).order_by(Appointment.appointment_datetime.desc()).all()
    history = []
    visit_counter = len(appts)
    for appt in appts:
        treatment = appt.treatments[0] if appt.treatments else None
        diagnosis = 'Pending'
        prescription = 'Pending'
        medicines = 'Pending'
        tests_done = 'None'
        visit_type = 'In-person'
        doctor = appt.doctor.user.name

        if treatment:
            diagnosis = treatment.diagnosis
            prescription = treatment.notes
            medicines = treatment.prescription
            
            test_keywords = {
                "ECG": "ECG",
                "Blood": "Blood Test",
                "infection": "Blood Test",
                "X-ray": "X-ray",
                "MRI": "MRI",
                "Cardiac": "ECG",
                "Coronary Artery Disease": "Coronary Angiogram",
                "Arrhythmia": "ECG (Electrocardiogram)",
                "Heart Failure": "Echocardiogram",
                "Myocardial Infarction": "Troponin Blood Test",
                "Deep Vein Thrombosis": "Doppler Ultrasound",
                "Epilepsy": "EEG (Electroencephalogram)",
                "Stroke": "CT Scan (Head)",
                "Meningitis": "Lumbar Puncture",
                "Multiple Sclerosis": "MRI (Brain/Spine)",
                "Neuropathy": "Nerve Conduction Velocity Test",
                "Breast Cancer": "Mammogram & Biopsy",
                "Colorectal Cancer": "Colonoscopy",
                "Leukemia": "Bone Marrow Aspiration",
                "Lung Cancer": "Bronchoscopy",
                "Prostate Cancer": "PSA Blood Test",
                "Melanoma": "Skin Biopsy",
                "Contact Dermatitis": "Patch Test",
                "Fungal Infection": "KOH Preparation",
                "Psoriasis": "Dermoscopy",
                "Scabies": "Skin Scraping Microscopy",
                "Bone Fracture": "X-Ray",
                "ACL Tear": "MRI",
                "Carpal Tunnel Syndrome": "Electromyography (EMG)",
                "Osteoporosis": "DEXA Scan",
                "Rotator Cuff Tear": "Ultrasound",
                "Strep Throat": "Rapid Antigen Detection Test (RADT)",
                "Asthma": "Spirometry",
                "Urinary Tract Infection": "Urine Culture",
                "Otitis Media": "Pneumatic Otoscopy",
                "RSV": "RSV Antigen Test"
            }

            for keyword, test_name in test_keywords.items():
                if keyword in treatment.notes or treatment.diagnosis:
                    tests_done = test_name
                    break
        
        history.append({
            'visit_no': visit_counter,
            'visit_type': visit_type,
            'tests_done': tests_done,
            'date': appt.appointment_datetime.strftime("%Y-%m-%d"),
            'diagnosis': diagnosis,
            'prescription': prescription,
            'medicines': medicines,
            'status': appt.status,
            'doctor': doctor
        })
        visit_counter -= 1
    
    return jsonify(history)

# APPOINTMENTS
@admin_bp.route('/api/admin/appointments/history', methods=['GET'])
@token_required
@role_required('admin')
def appointments_history(current_user):
    appts = Appointment.query.order_by(Appointment.appointment_datetime.desc()).all()
    results = []
    
    for appt in appts:
        doc_name = appt.doctor.user.name if (appt.doctor and appt.doctor.user) else "Unknown"
        pat_name = appt.patient_profile.user.name if (appt.patient_profile and appt.patient_profile.user) else "Unknown"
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
            'date': appt.appointment_datetime.strftime("%Y-%m-%d"),
            'time': appt.appointment_datetime.strftime("%H:%M"),
            'status': appt.status,
            'diagnosis': treatment.diagnosis if treatment else '',
            'prescription': treatment.prescription if treatment else ''
        })
    return jsonify(results)

@admin_bp.route('/api/admin/export/appointments/csv', methods=['GET'])
@token_required
@role_required('admin')
def export_appointments_csv(current_user):
    """Export all appointments as CSV file"""
    appts = Appointment.query.order_by(Appointment.appointment_datetime.desc()).all()
    
    if len(appts) == 0:
        return jsonify({'msg': 'No appointments to export'}), 404
    
    output = StringIO()
    writer = csv.writer(output)
    
    writer.writerow([
        'Appointment ID',
        'Appointment Code',
        'Date',
        'Time',
        'Doctor Name',
        'Patient Name',
        'Department',
        'Status',
        'Diagnosis',
        'Prescription'
    ])
    
    for appt in appts:
        doc_name = appt.doctor.user.name if (appt.doctor and appt.doctor.user) else "Unknown"
        pat_name = appt.patient_profile.user.name if (appt.patient_profile and appt.patient_profile.user) else "Unknown"
        dept_name = appt.doctor.department.name if (appt.doctor and appt.doctor.department) else "General"
        treatment = appt.treatments[0] if appt.treatments else None
        
        writer.writerow([
            appt.id,
            appt.appointment_code,
            appt.appointment_datetime.strftime("%Y-%m-%d"),
            appt.appointment_datetime.strftime("%H:%M"),
            doc_name,
            pat_name,
            dept_name,
            appt.status,
            treatment.diagnosis if treatment else '',
            treatment.prescription if treatment else ''
        ])
    
    output.seek(0)
    response = make_response(output.getvalue())
    response.headers['Content-Type'] = 'text/csv'
    response.headers['Content-Disposition'] = f'attachment; filename=appointments_history_{datetime.now().strftime("%Y%m%d")}.csv'
    
    return response

# USER MANAGEMENT
@admin_bp.route('/api/admin/user/<int:user_id>/blacklist', methods=['PUT'])
@token_required
@role_required('admin')
def toggle_blacklist(current_user, user_id):
    user = User.query.get_or_404(user_id)
    user.is_blacklisted = not user.is_blacklisted
    db.session.commit()
    status = "blocked" if user.is_blacklisted else "active"
    return jsonify({'msg': f'User is now {status}', 'is_blacklisted': user.is_blacklisted})

# ANALYTICS
@admin_bp.route('/api/admin/departments/stats', methods=['GET'])
@token_required
@role_required('admin')
def get_department_stats(current_user):
    """Get appointment counts per department for analytics"""
    try:
        query = text("""
            SELECT 
                d.name,
                COUNT(a.id) as appointment_count
            FROM departments d
            LEFT JOIN doctors doc ON d.id = doc.department_id
            LEFT JOIN appointments a ON doc.id = a.doctor_id
            GROUP BY d.id, d.name
            ORDER BY appointment_count DESC
        """)
        
        result = db.session.execute(query)
        departments = [
            {
                "name": row.name,
                "appointment_count": row.appointment_count or 0
            }
            for row in result
        ]
        
        return jsonify(departments), 200
        
    except Exception as e:
        print(f"Error fetching department stats: {str(e)}")
        return jsonify({"msg": "Failed to fetch department stats"}), 500
