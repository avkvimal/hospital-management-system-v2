from datetime import datetime, timezone
from controllers.extensions import db, cache

class Treatment(db.Model):
    """Treatment record for an appointment"""
    
    __tablename__ = 'treatments'

    id = db.Column(db.Integer, primary_key=True)
    
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointments.id'), nullable=False)

    diagnosis = db.Column(db.Text, nullable=False)
    
    prescription = db.Column(db.Text, nullable=True) 
    
    notes = db.Column(db.Text, nullable=True)
    
    # Additional required fields for treatment management
    treatment_date = db.Column(db.Date, nullable=True)
    
    follow_up_required = db.Column(db.Boolean, default=False, nullable=False)
    
    follow_up_date = db.Column(db.Date, nullable=True)

    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return f'<Treatment {self.id} for Appt {self.appointment_id}>'