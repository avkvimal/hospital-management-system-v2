from datetime import datetime, timezone
from controllers.extensions import db

class PatientProfile(db.Model):
    """Additional data for a patient in hospital"""

    __tablename__ = 'patients'

    id = db.Column(db.Integer, primary_key=True)
    
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)
    
    emergency_contact = db.Column(db.String(15), nullable=True)
    insurance_provider = db.Column(db.String(100), nullable=True)
    insurance_number = db.Column(db.String(30), nullable=True)
    allergies = db.Column(db.Text, nullable=True)
    blood_group = db.Column(db.String(4), nullable=True)
    
    # Lambda to ensure the time is calculated when the row is inserted, not when app starts
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # To call patient.appointments to see their history
    appointments = db.relationship(
        'Appointment',
        backref='patient_profile', # Access patient from appointment via appt.patient_profile
        lazy=True,
        foreign_keys='Appointment.patient_id',
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<PatientProfile {self.user_id}>"