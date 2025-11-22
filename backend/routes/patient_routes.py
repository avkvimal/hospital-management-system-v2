from flask import Blueprint, request, jsonify
from controllers.extensions import db
from models import User, DoctorProfile, Department, Appointment, Treatment
from functools import wraps

patient_bp = Blueprint('patient_bp', __name__)

def patient_required(fn):
    @wraps(fn)
    def decorated(*args, **kwargs):
        # JWT verification & role check (see previous solutions)
        # Ensure role == 'patient', else return 403
        return fn(*args, **kwargs)
    return decorated

# Patient dashboard: show departments, upcoming appointments
@patient_bp.route('/api/patient/dashboard', methods=['GET'])
@patient_required
def dashboard():
    user_id = request.args.get('user_id')
    appointments = Appointment.query.filter_by(patient_id=user_id).order_by(Appointment.appointment_date.asc()).all()
    depts = Department.query.all()
    return jsonify({
        'departments': [{"id": d.id, "name": d.name} for d in depts],
        'appointments': [{
            "id": a.id,
            "doctor_name": DoctorProfile.query.get(a.doctor_profile_id).doctor_code,
            "department": Department.query.get(DoctorProfile.query.get(a.doctor_profile_id).department_id).name,
            "date": a.appointment_date.isoformat(),
            "time": a.appointment_time.strftime("%H:%M"),
            "status": a.status
        } for a in appointments]
    })

# Search doctors by department, name, or specialization
@patient_bp.route('/api/patient/doctors/search', methods=['GET'])
@patient_required
def search_doctors():
    q = request.args.get('q', '')
    department_id = request.args.get('department_id')
    query = DoctorProfile.query
    if department_id:
        query = query.filter_by(department_id=department_id)
    if q:
        query = query.filter(
            (DoctorProfile.specialization.ilike(f"%{q}%")) | 
            (DoctorProfile.doctor_code.ilike(f"%{q}%"))
        )
    doctors = query.all()
    return jsonify([{
        "id": d.id,
        "doctor_code": d.doctor_code,
        "specialization": d.specialization,
        "is_available": d.is_available
    } for d in doctors])

# Book new appointment
@patient_bp.route('/api/patient/appointment', methods=['POST'])
@patient_required
def book_appointment():
    data = request.get_json()
    doctor_id = data['doctor_profile_id']
    appt_date = data['appointment_date']
    appt_time = data['appointment_time']
    # Conflict prevention
    if Appointment.has_booking_conflict(doctor_id, appt_date, appt_time):
        return jsonify({'msg': 'This time slot is already booked for the doctor.'}), 400
    appointment = Appointment(
        appointment_code=data.get("appointment_code"),
        patient_id=data['patient_id'],
        doctor_profile_id=doctor_id,
        appointment_date=appt_date,
        appointment_time=appt_time,
        reason=data.get('reason', ''),
        status='booked'
    )
    db.session.add(appointment)
    db.session.commit()
    return jsonify({'msg': 'Appointment booked', 'id': appointment.id})

# Cancel appointment
@patient_bp.route('/api/patient/appointment/<int:appointment_id>/cancel', methods=['PUT'])
@patient_required
def cancel_appointment(appointment_id):
    appt = Appointment.query.get_or_404(appointment_id)
    appt.status = 'cancelled'
    appt.ended_at = db.func.now()
    db.session.commit()
    return jsonify({'msg': 'Appointment cancelled'})

# Patient profile update
@patient_bp.route('/api/patient/profile', methods=['PUT'])
@patient_required
def update_profile():
    user_id = request.json.get('user_id')
    user = User.query.get_or_404(user_id)
    # Allow updating name, mobile, address, etc.
    for field in ['name', 'mobile', 'address', 'pin_code']:
        if field in request.json:
            setattr(user, field, request.json[field])
    db.session.commit()
    return jsonify({'msg': 'Profile updated'})

@patient_bp.route('/api/patient/history', methods=['GET'])
@patient_required
def appointment_history():
    user_id = request.args.get('user_id')
    appts = Appointment.query.filter_by(patient_id=user_id).order_by(Appointment.appointment_date.desc()).all()
    results = []
    for appt in appts:
        doctor = DoctorProfile.query.get(appt.doctor_profile_id)
        treatment = Treatment.query.filter_by(appointment_id=appt.id).first()
        results.append({
            'id': appt.id,
            'doctor': doctor.doctor_code if doctor else '',
            'date': appt.appointment_date.isoformat(),
            'time': appt.appointment_time.strftime("%H:%M"),
            'status': appt.status,
            'diagnosis': treatment.diagnosis if treatment else '',
            'prescription': treatment.prescription if treatment else '',
            'notes': treatment.notes if treatment else ''
        })
    return jsonify(results)
