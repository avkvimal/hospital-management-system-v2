# Import Modules
from datetime import datetime, timezone, timedelta
from controllers.extensions import db
from .doctor import DoctorProfile

# Department/ Specilization Model
class Department(db.Model):
    "Department model for representing a medical specilization"
    
    id = db.Column(db.Integer, primary_key=True)
    department_code = db.Column(db.String(20), unique=True, nullable=False)  # User-friendly ID
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable= True)
    created_at = db.Column(db.DateTime, default=datetime.now(timezone.utc))

    # Relationships with doctors
    doctors = db.relationship("DoctorProfile", backref="department", lazy=True, cascade='all, delete-orphan')
def doctors_count(self):
    """Get total number of doctors registered in this department"""
    return DoctorProfile.query.filter_by(department_id=self.id).count()