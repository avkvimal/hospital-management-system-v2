from datetime import datetime, timezone
from controllers.extensions import db, cache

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
        lazy=True
    )

    def get_doctors_count(self):
        """Get total number of doctors registered in this department"""
        return len(self.doctors)
    
    def can_delete(self):
        """Check if department can be safely deleted"""
        return self.get_doctors_count() == 0
    
    def safe_delete(self):
        """Only delete if no doctors are assigned"""
        if not self.can_delete():
            raise ValueError(f"Cannot delete department '{self.name}': {self.get_doctors_count()} doctor(s) still assigned")
        db.session.delete(self)
        db.session.commit()

    def __repr__(self):
        return f'<Department {self.name}>'