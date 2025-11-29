from datetime import datetime, timezone, timedelta
import math
import uuid
from controllers.extensions import db
from models.doctor import Doctor

class Appointment(db.Model):
    __tablename__ = 'appointments'

    id = db.Column(db.Integer, primary_key=True)
    appointment_code = db.Column(db.String(20), unique=True, nullable=False)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctors.id'), nullable=False)
    appointment_datetime = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), nullable=False, default='booked')
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    started_at = db.Column(db.DateTime, nullable=True)
    ended_at = db.Column(db.DateTime, nullable=True)
    reason = db.Column(db.String(255), nullable=True)
    notes = db.Column(db.Text, nullable=True)
    
    original_slot = db.Column(db.String(50), nullable=True)

    treatments = db.relationship('Treatment', backref='appointment', lazy=True, cascade='all, delete-orphan')
    payments = db.relationship('Payment', backref='appointment', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Appointment {self.appointment_code}>'

    def generate_code(self):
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
        self._restore_slot()  # Restore slot when cancelling
        db.session.commit()

    def _restore_slot(self):
        """Restore the slot back to doctor's availability when appointment is cancelled"""
        if not self.original_slot:
            return  # Nothing to restore
        
        date_str = self.appointment_datetime.strftime('%Y-%m-%d')
        doctor = self.doctor
        
        if not doctor:
            return
        
        # Get current slots for that day
        if isinstance(doctor.availability, list):
            for day in doctor.availability:
                if day['date'] == date_str:
                    # Add slot back if not already present
                    if self.original_slot not in day['slots']:
                        day['slots'].append(self.original_slot)
                        # Sort slots for better UX
                        day['slots'].sort()
                    break
        elif isinstance(doctor.availability, dict):
            if date_str in doctor.availability:
                if self.original_slot not in doctor.availability[date_str]:
                    doctor.availability[date_str].append(self.original_slot)
                    doctor.availability[date_str].sort()
        
        # Mark as modified
        from sqlalchemy.orm.attributes import flag_modified
        flag_modified(doctor, 'availability')
        
        db.session.commit()


    def is_active(self):
        return self.status in ['booked', 'in_progress']

    def get_duration(self):
        if not self.started_at:
            return 0
        end_time = self.ended_at if self.ended_at else datetime.now(timezone.utc)
        if self.started_at.tzinfo is None: self.started_at = self.started_at.replace(tzinfo=timezone.utc)
        if end_time.tzinfo is None: end_time = end_time.replace(tzinfo=timezone.utc)
        return max(0, (end_time - self.started_at).total_seconds() / 60)

    def calculate_cost(self):
        base_fee = self.doctor.consultation_fee if self.doctor else 0
        minutes = self.get_duration()
        if minutes <= 15: return base_fee
        extra_blocks = math.ceil((minutes - 15) / 15)
        return base_fee + (extra_blocks * (base_fee * 0.25))

    @staticmethod
    def has_conflict(doctor_id, check_datetime):
        date_str = check_datetime.strftime('%Y-%m-%d')
        time_str = check_datetime.strftime('%H:%M')
        
        doctor = Doctor.query.get(doctor_id)
        if not doctor: return True
        
        available_slots = doctor.get_available_slots(date_str)
        
        # Check if the exact time exists OR if it matches the start of a range
        slot_found = False
        for slot in available_slots:
            # Matches "08:00" OR "08:00 - 12:00"
            if slot == time_str or slot.startswith(time_str):
                slot_found = True
                break
        
        if not slot_found:
            return True # If slot is NOT in doctor's availability list, it's a conflict
        
        # Check for overlaps with existing appointments
        start_window = check_datetime - timedelta(minutes=29)
        end_window = check_datetime + timedelta(minutes=29)

        conflict = Appointment.query.filter(
            Appointment.doctor_id == doctor_id,
            Appointment.status.in_(['booked', 'in_progress']),
            Appointment.appointment_datetime.between(start_window, end_window)
        ).first()
        
        return conflict is not None

    def book_slot(self):
        """Finds the correct string range in DB and removes it"""
        if self.status != 'booked': return False
        
        date_str = self.appointment_datetime.strftime('%Y-%m-%d')
        time_str = self.appointment_datetime.strftime('%H:%M')
        
        doctor = self.doctor
        if not doctor: return False
        
        available_slots = doctor.get_available_slots(date_str)
        
        # Find the actual range string to remove
        target_slot = None
        for slot in available_slots:
            if slot == time_str or slot.startswith(time_str):
                target_slot = slot
                break
        
        if not target_slot:
            return False  # Slot not found in availability
        
        # Save original slot for restoration
        self.original_slot = target_slot
        
        # Remove slot from list
        available_slots.remove(target_slot)
        
        # Update the specific day in the availability structure
        if isinstance(doctor.availability, list):
            for day in doctor.availability:
                if day['date'] == date_str:
                    day['slots'] = available_slots
                    break
        elif isinstance(doctor.availability, dict):
            if date_str in doctor.availability:
                doctor.availability[date_str] = available_slots
        
        # CRITICAL: Mark the doctor's availability as modified to trigger SQLAlchemy update
        from sqlalchemy.orm.attributes import flag_modified
        flag_modified(doctor, 'availability')
        
        # Commit changes to database
        db.session.commit()
        
        return True  # Booking successful