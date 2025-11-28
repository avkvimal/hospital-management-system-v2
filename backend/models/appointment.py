from datetime import datetime, timezone, timedelta
import math
import uuid
from controllers.extensions import db
from models.doctor import Doctor
class Appointment(db.Model):
    """Appointment model for doctor-patient consultations"""
    __tablename__ = 'appointments'

    id = db.Column(db.Integer, primary_key=True)
    appointment_code = db.Column(db.String(20), unique=True, nullable=False)

    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctors.id'), nullable=False)

    appointment_datetime = db.Column(db.DateTime, nullable=False)
    
    status = db.Column(db.String(20), nullable=False, default='booked')  # booked, in_progress, completed, cancelled
    
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    started_at = db.Column(db.DateTime, nullable=True)
    ended_at = db.Column(db.DateTime, nullable=True)

    reason = db.Column(db.String(255), nullable=True)
    notes = db.Column(db.Text, nullable=True)

    treatments = db.relationship(
        'Treatment',
        backref='appointment',
        lazy=True,
        cascade='all, delete-orphan'
    )

    payments = db.relationship(
        'Payment',
        backref='appointment',
        lazy=True,
        cascade='all, delete-orphan'
    )

    def __repr__(self):
        return f'<Appointment {self.appointment_code}>'

    def generate_code(self):
        """Generate a unique appointment code, e.g., APPT-YYYYMMDD-XXXX"""
        if not self.appointment_code:
            date_str = self.appointment_datetime.strftime('%Y%m%d')
            unique_id = str(uuid.uuid4())[:4].upper()
            self.appointment_code = f'APPT-{date_str}-{unique_id}'

    def start(self):
        self.started_at = datetime.now(timezone.utc)
        self.status = 'in_progress'
        db.session.commit()

    def complete(self):
        self.ended_at = datetime.now(timezone.utc)
        self.status = 'completed'
        db.session.commit()

    def cancel(self):
        self.ended_at = datetime.now(timezone.utc)
        self.status = 'cancelled'
        # Optionally, restore the slot in doctor's availability upon cancellation
        # self._restore_slot()
        db.session.commit()

    def is_active(self):
        return self.status in ['booked', 'in_progress']

    def get_duration(self):
        """Calculates duration in minutes"""
        if not self.started_at:
            return 0
        
        end_time = self.ended_at if self.ended_at else datetime.now(timezone.utc)
        
        if self.started_at.tzinfo is None:
            self.started_at = self.started_at.replace(tzinfo=timezone.utc)
        if end_time.tzinfo is None:
            end_time = end_time.replace(tzinfo=timezone.utc)

        duration = end_time - self.started_at
        return max(0, duration.total_seconds() / 60) # Return minutes

    def calculate_cost(self):
        """Calculate cost based on Doctor's fee + Duration"""
        base_fee = self.doctor.consultation_fee if self.doctor else 0
        
        minutes = self.get_duration()
        if minutes <= 15:
            return base_fee
            
        # Extra charge logic
        extra_blocks = math.ceil((minutes - 15) / 15)
        return base_fee + (extra_blocks * (base_fee * 0.25))

    @staticmethod
    def has_conflict(doctor_id, check_datetime):
        # Extract date and time strings for availability check
        date_str = check_datetime.strftime('%Y-%m-%d')
        time_str = check_datetime.strftime('%H:%M')
        
        # 1. Check doctor's availability for the exact slot
        doctor = Doctor.query.get(doctor_id)
        if not doctor:
            return True  # Invalid doctor, conflict
        
        available_slots = doctor.get_available_slots(date_str)
        if time_str not in available_slots:
            return True  # Slot not available
        
        # 2. Check for overlapping appointments (30-min window for slot alignment)
        start_window = check_datetime - timedelta(minutes=30)
        end_window = check_datetime + timedelta(minutes=30)

        conflict = Appointment.query.filter(
            Appointment.doctor_id == doctor_id,
            Appointment.status.in_(['booked', 'in_progress']),
            Appointment.appointment_datetime.between(start_window, end_window)
        ).first()
        
        return conflict is not None

    def book_slot(self):
        """Book the appointment and remove the slot from doctor's availability"""
        if self.status != 'booked':
            return False
        
        date_str = self.appointment_datetime.strftime('%Y-%m-%d')
        time_str = self.appointment_datetime.strftime('%H:%M')
        
        doctor = self.doctor
        if not doctor:
            return False
        
        available_slots = doctor.get_available_slots(date_str)
        if time_str in available_slots:
            available_slots.remove(time_str)
            doctor.update_availability({**doctor.availability, date_str: available_slots})
            self.generate_code()  # Ensure code is set
            db.session.commit()
            return True
        return False

    def _restore_slot(self):
        """Internal: Restore slot upon cancellation (call in cancel() if desired)"""
        if self.status != 'cancelled':
            return
        
        date_str = self.appointment_datetime.strftime('%Y-%m-%d')
        time_str = self.appointment_datetime.strftime('%H:%M')
        
        doctor = self.doctor
        if not doctor:
            return
        
        current_slots = doctor.get_available_slots(date_str)
        if time_str not in current_slots:
            current_slots.append(time_str)
            current_slots.sort()  # Keep sorted
            doctor.update_availability({**doctor.availability, date_str: current_slots})
            db.session.commit()