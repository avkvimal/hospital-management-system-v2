# Import Modules
from datetime import datetime, timezone, timedelta
import math
from controllers.extensions import db

# Appointment Model
class Appointment(db.Model):
    """Appointment model for doctor-patient consultations"""

    id = db.Column(db.Integer, primary_key=True)
    appointment_code = db.Column(db.String(20), unique=True, nullable=False)  # Unique booking ID

    # Links
    patient_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    doctor_profile_id = db.Column(db.Integer, db.ForeignKey('doctor_profile.id'), nullable=False)

    # Scheduling
    appointment_date = db.Column(db.Date, nullable=False, default=lambda: datetime.now(timezone.utc).date())
    appointment_time = db.Column(db.Time, nullable=False, default=lambda: datetime.now(timezone.utc).time())
    appointment_datetime = db.Column(db.DateTime, nullable=False, default=datetime.now(timezone.utc))

    # Lifecycle
    status = db.Column(
        db.String(20),
        nullable=False,
        default='booked'
    )  # booked, in_progress, completed, cancelled

    created_at = db.Column(db.DateTime, default=datetime.now(timezone.utc))
    started_at = db.Column(db.DateTime, nullable=True)
    ended_at = db.Column(db.DateTime, nullable=True)

    # Optional: basic fields about reason
    reason = db.Column(db.String(255), nullable=True)
    notes = db.Column(db.Text, nullable=True)

    # Relationships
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
        return f'<Appointment {self.appointment_code} - Patient {self.patient_id}>'

    def start(self):
        """Mark appointment as in progress"""
        self.started_at = datetime.now(timezone.utc)
        self.status = 'in_progress'

    def complete(self):
        """Mark appointment as completed"""
        self.ended_at = datetime.now(timezone.utc)
        self.status = 'completed'

    def cancel(self):
        """Cancel appointment"""
        self.ended_at = datetime.now(timezone.utc)
        self.status = 'cancelled'

    def is_active(self):
        """Check if appointment is not completed or cancelled"""
        return self.status in ['booked', 'in_progress']

    def get_duration(self):
        """Get duration of appointment with consistent timezone handling"""
        if not self.started_at:
            return timedelta(0)

        if self.started_at.tzinfo is None:
            start_time = self.started_at.replace(tzinfo=timezone.utc)
        else:
            start_time = self.started_at.astimezone(timezone.utc)

        if self.ended_at:
            if self.ended_at.tzinfo is None:
                end_time = self.ended_at.replace(tzinfo=timezone.utc)
            else:
                end_time = self.ended_at.astimezone(timezone.utc)
        else:
            end_time = datetime.now(timezone.utc)

        duration = end_time - start_time
        if duration.total_seconds() < 0:
            return timedelta(0)

        return duration

    def calculate_consultation_cost(self):
        """Calculate consultation cost based on doctor fee and duration if needed"""
        base_fee = self.doctor_profile.consultation_fee if self.doctor_profile else 0

        # Example: minimum 15 min charged as base, can extend logic later
        duration = self.get_duration()
        minutes = duration.total_seconds() / 60.0
        if minutes <= 15:
            return base_fee

        # For example, charge extra per 15 min block beyond first
        extra_blocks = math.ceil((minutes - 15) / 15)
        extra_fee = extra_blocks * (base_fee * 0.25)  # 25% of base per extra block
        return base_fee + extra_fee
    def complete(self):
        self.status = 'completed'
        self.ended_at = db.func.now()
        db.session.commit()

def cancel(self):
        self.status = 'cancelled'
        self.ended_at = db.func.now()
        db.session.commit()

def cancel(self):
    self.status = 'cancelled'
    self.ended_at = db.func.now()
    db.session.commit()

@staticmethod
def has_booking_conflict(doctor_profile_id, appointment_date, appointment_time):
    #For preventing two appointments for the same doctor at same time
    date = appointment_date
    time = appointment_time
    conflict = Appointment.query.filter_by(
        doctor_profile_id=doctor_profile_id, 
        appointment_date=date, 
        appointment_time=time,
        status='booked'
    ).first()
    return conflict is not None