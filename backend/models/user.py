# Import Modules
from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy
from controllers.extensions import db, cache
from werkzeug.security import generate_password_hash, check_password_hash

# User Model
class User(db.Model):
    """User model for admin, doctor, and patient accounts"""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)

    name = db.Column(db.String(100), nullable=False)
    mobile = db.Column(db.String(15), unique=True, nullable=False)
    address = db.Column(db.Text, nullable=True)
    pin_code = db.Column(db.String(6), nullable=False)

    role = db.Column(db.String(20), nullable=False)
    is_blacklisted = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships (Linking to specific roles)
    doctor_profile = db.relationship('Doctor', backref='user', uselist=False)
    patient_profile = db.relationship('PatientProfile', backref='user', uselist=False)

    def __repr__(self):
        return f'<User {self.username} - {self.role}>'

    def is_admin(self):
        return self.role == 'admin'

    def is_doctor(self):
        return self.role == 'doctor'

    def is_patient(self):
        return self.role == 'patient'

    def blacklist(self):
        self.is_blacklisted = True
        db.session.commit()

    def unblacklist(self):
        self.is_blacklisted = False
        db.session.commit()
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)