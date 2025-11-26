from datetime import datetime, timezone, timedelta
import math
from controllers.extensions import db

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
        """
        Check if doctor is busy.
        Logic: A conflict exists if a doctor has a 'booked' or 'in_progress'
        appointment within 15 minutes of the requested time.
        """
        # Define the window (e.g., appointment takes 15 mins)
        start_window = check_datetime - timedelta(minutes=15)
        end_window = check_datetime + timedelta(minutes=15)

        conflict = Appointment.query.filter(
            Appointment.doctor_id == doctor_id,
            Appointment.status.in_(['booked', 'in_progress']),
            Appointment.appointment_datetime.between(start_window, end_window)
        ).first()
        
        return conflict is not None