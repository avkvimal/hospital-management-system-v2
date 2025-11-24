from datetime import datetime, timezone
from controllers.extensions import db

class Treatment(db.Model):
    """Treatment record for an appointment"""
    
    __tablename__ = 'treatments'

    id = db.Column(db.Integer, primary_key=True)
    
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointments.id'), nullable=False)

    diagnosis = db.Column(db.Text, nullable=False)
    
    prescription = db.Column(db.Text, nullable=True) 
    
    notes = db.Column(db.Text, nullable=True)

    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return f'<Treatment {self.id} for Appt {self.appointment_id}>'