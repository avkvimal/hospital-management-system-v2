from datetime import datetime, timezone
from controllers.extensions import db, cache

class Doctor(db.Model):
    __tablename__ = 'doctors'

    id = db.Column(db.Integer, primary_key=True)
    doctor_code = db.Column(db.String(20), unique=True, nullable=False)
    
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)
    
    department_id = db.Column(db.Integer, db.ForeignKey('departments.id'), nullable=False)

    specialization = db.Column(db.String(100), nullable=False)
    qualifications = db.Column(db.String(200), nullable=True)
    experience_years = db.Column(db.Integer, default=0, nullable=False)

    is_available = db.Column(db.Boolean, default=True, nullable=False)
    consultation_fee = db.Column(db.Float, nullable=False, default=0.0)
    
    # New field for storing availability as JSON (e.g., {'2025-11-28': ['09:00', '10:00']})
    availability = db.Column(db.JSON, nullable=True, default=list)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    appointments = db.relationship(
        'Appointment',
        backref='doctor',
        lazy=True,
        foreign_keys='Appointment.doctor_id',
        cascade="all, delete-orphan" 
    )

    def __repr__(self):
        return f'<Doctor {self.doctor_code} - {self.specialization}>'

    def is_currently_available(self):
        return self.is_available

    def get_upcoming_appointments(self):
        from .appointment import Appointment
        
        return Appointment.query.filter(
            Appointment.doctor_id == self.id,
            Appointment.status == 'booked',
            Appointment.appointment_datetime >= datetime.now(timezone.utc)
        ).all()

    def delete_with_cleanup(self):
        from .appointment import Appointment
        
        """Soft delete logic or cancellation logic"""
        active_appointments = Appointment.query.filter(
            Appointment.doctor_id == self.id,
            Appointment.status.in_(['booked', 'in_progress'])
        ).all()

        for appt in active_appointments:
            appt.status = 'cancelled'
            appt.notes = (appt.notes or "") + " [Auto-cancelled: Doctor removed]"
            
        
        db.session.commit()
        db.session.delete(self)
        
    def update_availability(self, availability_data):
        """Update doctor's availability for the next 7 days"""
        self.availability = availability_data
        db.session.commit()
        
    def get_available_slots(self, date_str):
            """
            Retrieves available slots for a specific date.
            Handles both:
            1. New List Format: [{"date": "2025-11-28", "slots": ["08:00 - 12:00"]}]
            2. Old Dict Format: {"2025-11-28": ["08:00 - 12:00"]}
            """
            if not self.availability:
                return []

            # Handle New List Format
            if isinstance(self.availability, list):
                for day_record in self.availability:
                    if day_record.get('date') == date_str:
                        return day_record.get('slots', [])
                return []

            # Handle Old Dictionary Format
            elif isinstance(self.availability, dict):
                return self.availability.get(date_str, [])
                
            return []
        
    def has_slot_available(self, date_str, time_slot):
        """Check if a specific time slot is available on a date"""
        slots = self.get_available_slots(date_str)
        return time_slot in slots