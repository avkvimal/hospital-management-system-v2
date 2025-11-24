from datetime import datetime, timezone
from controllers.extensions import db

class Department(db.Model):
    """Department model for representing a medical specialization"""
    __tablename__ = 'departments'
    
    id = db.Column(db.Integer, primary_key=True)
    department_code = db.Column(db.String(20), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    doctors = db.relationship(
        'Doctor', 
        backref='department', 
        lazy=True, 
        cascade='all, delete-orphan' # Warning: Deleting a department deletes all its doctors!
    )

    def get_doctors_count(self):
        """Get total number of doctors registered in this department"""
        return len(self.doctors)

    def __repr__(self):
        return f'<Department {self.name}>'