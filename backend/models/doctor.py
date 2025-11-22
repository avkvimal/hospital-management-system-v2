# Import Modules
from datetime import datetime, timezone, timedelta
from controllers.extensions import db
from .appointment import Appointment

# Doctor Profile Model
class DoctorProfile(db.Model):
    """Doctor profile model for doctors in the hospital"""

    id = db.Column(db.Integer, primary_key=True)
    doctor_code = db.Column(db.String(20), unique=True, nullable=False)  # User-friendly doctor ID
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    department_id = db.Column(db.Integer, db.ForeignKey('department.id'), nullable=False)

    specialization = db.Column(db.String(100), nullable=False)
    qualifications = db.Column(db.String(200), nullable=True)
    experience_years = db.Column(db.Integer, default=0, nullable=False)

    # Simple availability fields (can be extended to detailed schedule)
    is_available = db.Column(db.Boolean, default=True, nullable=False)
    consultation_fee = db.Column(db.Float, nullable=False, default=0.0)

    created_at = db.Column(db.DateTime, default=datetime.now(timezone.utc))

    # Relationships
    doctor_user = db.relationship('User', backref='doctor_profile', uselist=False)
    appointments = db.relationship(
        'Appointment',
        backref='doctor_profile',
        lazy=True,
        foreign_keys='Appointment.doctor_profile_id',
        cascade='all, delete-orphan'
    )

    def __repr__(self):
        return f'<DoctorProfile {self.doctor_code} - {self.specialization}>'

    def is_currently_available(self):
        """Check if doctor is marked as currently available for booking"""
        return self.is_available

    def get_upcoming_appointments(self):
        """Get all upcoming booked appointments for this doctor"""
        return Appointment.query.filter(
            Appointment.doctor_profile_id == self.id,
            Appointment.status == 'booked',
            Appointment.appointment_datetime >= datetime.now(timezone.utc)
        ).all()

    def delete_with_cleanup(self):
        """Delete doctor profile, ending or cancelling active appointments"""
        active_appointments = Appointment.query.filter(
            Appointment.doctor_profile_id == self.id,
            Appointment.status.in_(['booked', 'in_progress'])
        ).all()

        for appt in active_appointments:
            # Mark as cancelled or completed before deletion
            appt.status = 'cancelled'
            appt.ended_at = datetime.now(timezone.utc)

        db.session.delete(self)

    def mark_available(self, is_available=True):
        self.is_available = is_available
        db.session.commit()