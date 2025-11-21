# Import Modules
from datetime import datetime, timezone, timedelta
from controllers.extensions import db

# User Model
class User(db.Model):
    """User model admin, doctor and patient accounts"""
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    mobile = db.Column(db.String(15), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    address = db.Column(db.Text, nullable=True)
    pin_code = db.Column(db.String(6), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='user')
    created_at = db.Column(db.DateTime, default=datetime.now(timezone.utc))
    
    # Relationships
    # Patient and appointments they booked
    patient_appointments = db.relationship('Reservation', backref='user', lazy=True, foreign_keys='Appointment.patient_id')
    
    is_blacklisted = db.Column(db.Boolean, default=False)
    
    def __repr__(self):
        return f'<User {self.username}>'
    
    def is_admin(self):
        """Check if user is admin"""
        return self.role == 'admin'
    
    def is_doctor(self):
        """Check if user is manager"""
        return self.role == 'manager'
    
    def is_patient(self):
        """Check if user is staff"""
        return self.role == 'staff'
    
    def blacklist(self):
        """Blocklist"""
        self.is_blacklisted = True
        db.session.commit()

    def unblacklist(self):
        """Unblacklist"""
        self.is_blacklisted = False
        db.session.commit()