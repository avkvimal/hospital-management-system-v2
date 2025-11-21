from controllers.extensions import db
from datetime import datetime, timezone

#Patient Model
class PatientProfile(db.Model):
    """Additional data for a patient in hospital"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, unique=True)
    emergency_contact = db.Column(db.String(15), nullable=True)
    insurance_provider = db.Column(db.String(100), nullable=True)
    insurance_number = db.Column(db.String(30), nullable=True)
    allergies = db.Column(db.Text, nullable=True)
    blood_group = db.Column(db.String(4), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.now(timezone.utc))
    # Relationship to User
    user = db.relationship("User", backref="patient_profile", uselist=False)

    def __repr__(self):
        return f"<PatientProfile {self.user_id}>"
