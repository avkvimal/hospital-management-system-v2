from curses import wrapper
from flask import Blueprint, request, jsonify, Config
import jwt
from controllers.extensions import db
from models import User, DoctorProfile, Department, Appointment, Treatment
from functools import wraps
import csv
from flask import Response


admin_bp = Blueprint('admin_bp', __name__)

def admin_required(fn):
    @wraps(fn)
    def decorated(*args, **kwargs):
        token =request.headers.get("'Authorization", None)
        if not token:
            return jsonify({'msg': 'Missing token'}), 401
        try:
            payload =jwt.decode(token, Config.JWT_SECERET_KEY, algorithms = ['HS256'])
            if payload['role'] != 'admin':
                return jsonify({'msg': 'Unauthorized'}), 403
        except Exception:
            return jsonify({'msg': 'Invalid token'}), 401
        return fn(*args, **kwargs)
    return decorated

# Admin Dashboard Stats
@admin_bp.route('/api/admin/dashboard', methods=['GET'])
@admin_required
def dashboard():
    total_doctors = DoctorProfile.query.count()
    total_patients = User.query.filter_by(role='patient').count()
    total_appointments = Appointment.query.count()
    return jsonify({
        "total_doctors": total_doctors,
        "total_patients": total_patients,
        "total_appointments": total_appointments
    })

# Add new Doctor
@admin_required.route('/api/admin/doctor', methods=['POST'])
@admin_required
def add_doctor():
    data = request.get_json()
    user = User(
        username=data['username'],
        name=data['name'],
        mobile=data['mobile'],
        email=data['email'],
        password_hash=data['password_hash'],
        address=data['address'],
        pin_code=data['pin_code'],
        role='doctor'
    )
    db.session.add(user)
    db.session.commit()
    doctor_profile = DoctorProfile(
        doctor_code=data['doctor_code'],
        user_id=user.id,
         department_id=data['department_id'],
        specialization=data['specialization'],
        qualifications=data['qualifications'],
        experience_years=data.get('experience_years', 0),
        consultation_fee=data.get('consultation_fee', 0.0)
    )
    db.session.add(doctor_profile)
    db.session.commit()
    return jsonify({'msg': 'Doctor added successfully'}), 201

# Update Doctor's info
@admin_bp.route('/api/admin/doctor/<int:doctor_id>', methods=['PUT'])
@admin_required
def update_doctor(doctor_id):
    doctor = DoctorProfile.query.get_or_404(doctor_id)
    data = request.get_json()
    doctor.specialization = data.get('specilization', doctor.secilization)
    doctor.experience_years = data.get('experience_years', doctor.experience_years)
    doctor.consultation_fee = data.get('consultation_fee', doctor.consultation_fee)
    db.session.commit()
    return jsonify({'msg': 'Doctor updated'}), 200

# Blacklist/Remove a Doctor
@admin_bp.route('/api/admin/doctor/<int:doctor_id>', methods=['DELETE'])
@admin_required
def remove_doctor(doctor_id):
    doctor = DoctorProfile.query.get_or_404(doctor_id)
    user = User.query.get_or_404(doctor.user_id)
    db.session.delete(doctor)
    db.session.delete(user)  # Blacklist user or soft-delete as needed
    db.session.commit()
    return jsonify({'msg': 'Doctor removed from system'}), 200

# Search Doctors
@admin_bp.route('/api/admin/doctors/search', methods=['GET'])
@admin_required
def search_doctors():
    q = request.args.get('q')
    doctors = DoctorProfile.query.filter((DoctorProfile.specialization.ilike(f"%{q}%")) | (DoctorProfile.doctor_code.ilike(f"%{q}%"))).all()
    return jsonify([{"id": d.id, "mame": d.doctor_code, "specialization": d.specialization} for d in doctors])

# Remove/Blacklist Patient
@admin_bp.route('/api/admin/patient/<int:patient_id>', methods=['DELETE'])
@admin_required
def remove_patient(patient_id):
    patient = User.query.get_or_404(patient_id)
    db.session.delete(patient)
    db.session.commit()
    return jsonify({'msg': 'Patient removed from system'}), 200

# Search Patients
@admin_bp.route('/api/admin/patients/search', methods=['GET'])
@admin_required
def search_patients():
    q = request.args.get('q')
    patients = User.query.filter(
        (User.role == 'patient') &
        (
            (User.name.ilike(f"%{q}%")) |
            (User.email.ilike(f"%{q}%")) |
            (User.mobile.ilike(f"%{q}%"))
        )
    ).all()
    return jsonify([{"id": p.id, "name": p.name, "email": p.email, "mobile": p.mobile} for p in patients])

@admin_bp.route('/api/admin/appointments/history', methods=['GET'])
@admin_required
def appointments_history():
    appts = Appointment.query.order_by(Appointment.appointment_date.desc()).all()
    results = []
    for appt in appts:
        doctor = DoctorProfile.query.get(appt.doctor_profile_id)
        patient = User.query.get(appt.patient_id)
        treatment = Treatment.query.filter_by(appointment_id=appt.id).first()
        results.append({
            'appointment_id': appt.id,
            'appointment_code': getattr(appt, 'appointment_code', ''),
            'patient_name': patient.name if patient else '',
            'doctor_code': doctor.doctor_code if doctor else '',
            'department': Department.query.get(doctor.department_id).name if doctor else '',
            'date': appt.appointment_date.isoformat(),
            'time': appt.appointment_time.strftime("%H:%M") if hasattr(appt.appointment_time, "strftime") else str(appt.appointment_time),
            'status': appt.status,
            'diagnosis': treatment.diagnosis if treatment else '',
            'prescription': treatment.prescription if treatment else '',
            'notes': treatment.notes if treatment else ''
        })
    return jsonify(results)

@admin_bp.route('/api/admin/export/appointments/csv', methods=['GET'])
@admin_required
def export_appointments_csv():
    appts = Appointment.query.all()
    def generate():
        data = csv.writer([])
        yield ','.join(['ID', 'Patient', 'Doctor', 'Date', 'Time', 'Status', 'Diagnosis', 'Prescription', 'Notes']) + '\n'
        for appt in appts:
            doctor = DoctorProfile.query.get(appt.doctor_profile_id)
            patient = User.query.get(appt.patient_id)
            treatment = Treatment.query.filter_by(appointment_id=appt.id).first()
            row = [
                str(appt.id),
                patient.name if patient else '',
                doctor.doctor_code if doctor else '',
                appt.appointment_date.isoformat(),
                appt.appointment_time.strftime("%H:%M"),
                appt.status,
                treatment.diagnosis if treatment else '',
                treatment.prescription if treatment else '',
                treatment.notes if treatment else ''
            ]
            yield ','.join(row) + '\n'
    return Response(generate(), mimetype='text/csv')