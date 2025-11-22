from flask import Blueprint, request, jsonify
from controllers.extensions import db
from models import DoctorProfile, Appointment, Treatment, User
from functools import wraps

doctor_bp = Blueprint('doctor_bp', __name__)

def doctor_required(fn):
    @wraps(fn)
    def decorated(*args, **kwargs):
        # JWT verification & role check logic (see previous answers)
        # Ensure 'role' == 'doctor', else return 403
        return fn(*args, **kwargs)
    return decorated

# Doctor dashboard: upcoming appointments (by day or week)
@doctor_bp.route('/api/doctor/dashboard', methods=['GET'])
@doctor_required
def dashboard():
    doctor_id = request.args.get('doctor_id')
    appointments = Appointment.query.filter_by(doctor_profile_id=doctor_id, status='booked').order_by(Appointment.appointment_date.asc()).all()
    return jsonify([{
        "id": appt.id,
        "patient_name": User.query.get(appt.patient_id).name,
        "date": appt.appointment_date.isoformat(),
        "time": appt.appointment_time.isoformat(),
        "status": appt.status
    } for appt in appointments])

# Mark appointment as completed or cancelled
@doctor_bp.route('/api/doctor/appointment/<int:appointment_id>/status', methods=['PUT'])
@doctor_required
def update_appointment_status(appointment_id):
    data = request.get_json()
    appt = Appointment.query.get_or_404(appointment_id)
    if data.get('status') in ['completed', 'cancelled']:
        appt.status = data['status']
        appt.ended_at = db.func.now()
        db.session.commit()
        return jsonify({'msg': f'Appointment {appt.status}'}), 200
    return jsonify({'msg': 'Invalid status'}), 400

# Enter/edit diagnosis and prescriptions
@doctor_bp.route('/api/doctor/appointment/<int:appointment_id>/treatment', methods=['POST', 'PUT'])
@doctor_required
def update_treatment(appointment_id):
    data = request.get_json()
    if request.method == 'POST':
        treatment = Treatment(
            appointment_id=appointment_id,
            diagnosis=data.get('diagnosis'),
            prescription=data.get('prescription'),
            notes=data.get('notes')
        )
        db.session.add(treatment)
        db.session.commit()
        return jsonify({'msg': 'Treatment record added'}), 201
    elif request.method == 'PUT':
        treatment = Treatment.query.filter_by(appointment_id=appointment_id).first()
        treatment.diagnosis = data.get('diagnosis', treatment.diagnosis)
        treatment.prescription = data.get('prescription', treatment.prescription)
        treatment.notes = data.get('notes', treatment.notes)
        db.session.commit()
        return jsonify({'msg': 'Treatment record updated'}), 200

# Update own availability
@doctor_bp.route('/api/doctor/availability', methods=['PUT'])
@doctor_required
def set_availability():
    doctor_id = request.json.get('doctor_id')
    is_available = request.json.get('is_available')
    doctor = DoctorProfile.query.get_or_404(doctor_id)
    doctor.is_available = bool(is_available)
    db.session.commit()
    return jsonify({'msg': 'Availability updated'})

# List all assigned patients for doctor
@doctor_bp.route('/api/doctor/patients', methods=['GET'])
@doctor_required
def assigned_patients():
    doctor_id = request.args.get("doctor_id")
    appointments = Appointment.query.filter_by(doctor_profile_id=doctor_id).all()
    patient_ids = {appt.patient_id for appt in appointments if appt.status == 'booked'}
    patients = [User.query.get(pid) for pid in patient_ids]
    return jsonify([{"id": p.id, "name": p.name, "email": p.email} for p in patients])

# Get full patient history for selected patient
@doctor_bp.route('/api/doctor/patient/<int:patient_id>/history', methods=['GET'])
@doctor_required
def patient_history(patient_id):
    appointments = Appointment.query.filter_by(patient_id=patient_id, doctor_profile_id=request.args.get('doctor_id')).all()
    histories = []
    for appt in appointments:
        treatment = Treatment.query.filter_by(appointment_id=appt.id).first()
        histories.append({
            "appointment_id": appt.id,
            "date": appt.appointment_date.isoformat(),
            "diagnosis": treatment.diagnosis if treatment else "",
            "prescription": treatment.prescription if treatment else "",
            "notes": treatment.notes if treatment else "",
        })
    return jsonify(histories)

@doctor_bp.route('/api/doctor/history', methods=['GET'])
@doctor_required
def appointment_history():
    doctor_id = request.args.get('doctor_id')
    appts = Appointment.query.filter_by(doctor_profile_id=doctor_id).order_by(Appointment.appointment_date.desc()).all()
    results = []
    for appt in appts:
        patient = User.query.get(appt.patient_id)
        treatment = Treatment.query.filter_by(appointment_id=appt.id).first()
        results.append({
            'appointment_id': appt.id,
            'patient_name': patient.name if patient else '',
            'date': appt.appointment_date.isoformat(),
            'time': appt.appointment_time.strftime("%H:%M") if hasattr(appt.appointment_time, "strftime") else str(appt.appointment_time),
            'status': appt.status,
            'diagnosis': treatment.diagnosis if treatment else '',
            'prescription': treatment.prescription if treatment else '',
            'notes': treatment.notes if treatment else ''
        })
    return jsonify(results)
