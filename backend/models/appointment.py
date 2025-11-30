from datetime import datetime, timezone, timedelta
import math
import uuid
from controllers.extensions import db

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
    
    # Stores the exact slot string (e.g., "09:00 - 09:30") for restoration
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
        """
        Restore the slot back to doctor's availability when appointment is cancelled.
        Only restores if the slot isn't already there (i.e., if it was previously full).
        """
        if not self.original_slot:
            return
        
        date_str = self.appointment_datetime.strftime('%Y-%m-%d')
        doctor = self.doctor
        
        if not doctor:
            return
        
        availability = doctor.availability or []
        updated = False

        # Helper to check if slot exists (fuzzy match)
        def slot_exists(slot_list, target):
            clean_target = target.replace(" ", "")
            for s in slot_list:
                if s.replace(" ", "") == clean_target:
                    return True
            return False

        # Handle List Format
        if isinstance(availability, list):
            for day in availability:
                if day.get('date') == date_str:
                    # Only add back if it's MISSING (meaning the slot was previously full)
                    if not slot_exists(day['slots'], self.original_slot):
                        day['slots'].append(self.original_slot)
                        day['slots'].sort()
                        updated = True
                    break
        # Handle Dict Format
        elif isinstance(availability, dict):
            if date_str in availability:
                if not slot_exists(availability[date_str], self.original_slot):
                    availability[date_str].append(self.original_slot)
                    availability[date_str].sort()
                    updated = True
        
        if updated:
            doctor.availability = availability
            from sqlalchemy.orm.attributes import flag_modified
            flag_modified(doctor, 'availability')
            db.session.commit()

    @staticmethod
    def has_conflict(doctor_id, check_datetime):
        """
        Check capacity. Returns True ONLY if 5 or more people have booked this slot.
        """
        # Count existing CONFIRMED bookings for this exact time
        count = Appointment.query.filter(
            Appointment.doctor_id == doctor_id,
            Appointment.status.in_(['booked', 'in_progress']),
            Appointment.appointment_datetime == check_datetime
        ).count()
        
        # Conflict exists only if capacity (5) is reached
        return count >= 5

    def book_slot(self):
        """
        Manages slot removal from doctor's availability ONLY if capacity is reached.
        Assumes appointment is already added/flushed and capacity checks passed.
        Returns True on success, False if removal failed (but booking still valid).
        """
        if self.status != 'booked': 
            return False
        
        date_str = self.appointment_datetime.strftime('%Y-%m-%d')
        doctor = self.doctor
        if not doctor: 
            return False

        # Optional: Re-check count (but caller already did; this is safety)
        current_count = Appointment.query.filter(
            Appointment.doctor_id == doctor.id,
            Appointment.status.in_(['booked', 'in_progress']),
            Appointment.appointment_datetime == self.appointment_datetime
        ).count()

        if current_count < 5:
            print(f"Booking allowed ({current_count}/5). Slot remains open.")
            return True  # No removal needed

        # --- SLOT REMOVAL LOGIC (capacity reached) ---
        print(f"Capacity reached ({current_count}). Removing slot from availability.")
        
        available_slots = doctor.get_available_slots(date_str)
        target_slot = None

        # Fuzzy Matching Strategy
        if self.original_slot:
            # 1. Exact Match
            if self.original_slot in available_slots:
                target_slot = self.original_slot
            # 2. Fuzzy Match (Ignore Spaces)
            else:
                req_clean = self.original_slot.replace(" ", "")
                for slot in available_slots:
                    if slot.replace(" ", "") == req_clean:
                        target_slot = slot
                        break
        
        # 3. Fallback: Match by Time Start
        if not target_slot:
            time_only = self.appointment_datetime.strftime('%H:%M')
            for slot in available_slots:
                if slot.startswith(time_only):
                    target_slot = slot
                    break

        if not target_slot:
            print(f"⚠️ Warning: Could not find slot string '{self.original_slot}' to remove.")
            return True  # Booking succeeds, but slot not closed (rare)

        # Update original_slot to match DB exactly
        self.original_slot = target_slot
        
        # Remove from JSON
        availability = doctor.availability
        updated = False
        
        if isinstance(availability, list):
            for day in availability:
                if day.get('date') == date_str:
                    if target_slot in day['slots']:
                        day['slots'].remove(target_slot)
                        updated = True
                    break
        elif isinstance(availability, dict):
            if date_str in availability:
                if target_slot in availability[date_str]:
                    availability[date_str].remove(target_slot)
                    updated = True
        
        if updated:
            doctor.availability = availability
            from sqlalchemy.orm.attributes import flag_modified
            flag_modified(doctor, 'availability')
            
            # Clear Cache (matching key)
            try:
                from controllers.extensions import cache
                cache_key = f"doctor_availability_{doctor.id}"
                cache.delete(cache_key)
            except:
                pass
            
            print(f"Slot removed successfully.")
        else:
            print(f"Slot was already removed or not found.")
        
        return True