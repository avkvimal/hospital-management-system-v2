# Import Modules
from datetime import datetime, timezone, timedelta
from flask_sqlalchemy import SQLAlchemy
from controllers.extensions import db

# User Model
class User(db.Model):
    """User model for admin, doctor, and patient accounts"""

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    mobile = db.Column(db.String(15), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    address = db.Column(db.Text, nullable=True)
    pin_code = db.Column(db.String(6), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='user')
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    is_blacklisted = db.Column(db.Boolean, default=False)

    # Relationship: if Appointment model uses patient_id foreign key to users.id
    appointments = db.relationship(
        'Appointment',
        backref='patient', 
        lazy=True,
        foreign_keys='Appointment.patient_id'
    )

    def __repr__(self):
        return f'<User {self.username}>'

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
