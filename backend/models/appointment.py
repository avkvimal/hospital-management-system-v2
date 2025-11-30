from datetime import datetime, timezone, timedelta
import math
import uuid
from controllers.extensions import db, cache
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
        """
        Check if the requested time conflicts with:
        1. Doctor's availability (slot must exist)
        2. Existing appointments (no overlaps)
        """
        date_str = check_datetime.strftime('%Y-%m-%d')
        time_str = check_datetime.strftime('%H:%M')
        
        doctor = Doctor.query.get(doctor_id)
        if not doctor: 
            return True
        
        available_slots = doctor.get_available_slots(date_str)
        
        # Check if the time exists in any slot
        # Slots are stored as ranges like "08:00 - 12:00" or "16:00 - 21:00"
        slot_found = False
        for slot in available_slots:
            # Check if time matches the START of a slot range
            # "08:00 - 12:00" should match "08:00"
            if ' - ' in slot:
                slot_start = slot.split(' - ')[0].strip()
                if slot_start == time_str:
                    slot_found = True
                    break
            # Also handle exact match (if slot is stored as just "08:00")
            elif slot == time_str:
                slot_found = True
                break
        
        if not slot_found:
            print(f"❌ Slot not found: {time_str} not in {available_slots}")
            return True  # Conflict: slot doesn't exist
        
        # Check for overlaps with existing appointments
        start_window = check_datetime - timedelta(minutes=29)
        end_window = check_datetime + timedelta(minutes=29)

        conflict = Appointment.query.filter(
            Appointment.doctor_id == doctor_id,
            Appointment.status.in_(['booked', 'in_progress']),
            Appointment.appointment_datetime.between(start_window, end_window)
        ).first()
        
        if conflict:
            print(f"❌ Time conflict: Appointment already exists at {check_datetime}")
        
        return conflict is not None


    def book_slot(self):
        """
        Removes the booked slot from doctor's availability.
        Finds the slot range that contains the booking time and removes it.
        """
        if self.status != 'booked': 
            return False
        
        date_str = self.appointment_datetime.strftime('%Y-%m-%d')
        time_str = self.appointment_datetime.strftime('%H:%M')
        
        doctor = self.doctor
        if not doctor: 
            return False
        
        available_slots = doctor.get_available_slots(date_str)
        
        # Find the slot range that matches the booking time
        target_slot = None
        for slot in available_slots:
            # Check if this is a range slot like "08:00 - 12:00"
            if ' - ' in slot:
                slot_start = slot.split(' - ')[0].strip()
                if slot_start == time_str:
                    target_slot = slot
                    break
            # Handle exact match (if stored as "08:00")
            elif slot == time_str:
                target_slot = slot
                break
        
        if not target_slot:
            print(f"❌ Cannot book: Slot {time_str} not found in {available_slots}")
            return False  # Slot not found in availability
        
        print(f"Booking slot: {target_slot} on {date_str}")
        
        # Save original slot for restoration
        self.original_slot = target_slot
        
        # Remove slot from list
        available_slots.remove(target_slot)
        
        # Update the specific day in the availability structure
        if isinstance(doctor.availability, list):
            for day in doctor.availability:
                if day['date'] == date_str:
                    day['slots'] = available_slots
                    print(f"Updated availability for {date_str}: {available_slots}")
                    break
        elif isinstance(doctor.availability, dict):
            if date_str in doctor.availability:
                doctor.availability[date_str] = available_slots
                print(f"Updated availability for {date_str}: {available_slots}")
        
        # CRITICAL: Mark as modified to trigger SQLAlchemy update
        from sqlalchemy.orm.attributes import flag_modified
        flag_modified(doctor, 'availability')
        
        # Invalidate cache so patients see updated availability
        try:
            from controllers.extensions import cache
            cache_key = f"doctor_availability_{doctor.id}"
            cache.delete(cache_key)
            print(f"Cache invalidated for doctor {doctor.id}")
        except Exception as e:
            print(f"Cache invalidation failed: {str(e)}")
        
        # Commit changes to database
        db.session.commit()
        
        return True  # Booking successful