# Import Modules
from datetime import datetime, timezone, timedelta
from controllers.extensions import db

# Payment / Billing Model
class Payment(db.Model):
    """Payment model for appointment billing"""

    id = db.Column(db.Integer, primary_key=True)
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointment.id'), nullable=False)

    amount = db.Column(db.Float, nullable=False)
    payment_method = db.Column(db.String(20), default='online', nullable=False)  # e.g., online, cash, card
    status = db.Column(db.String(20), default='pending', nullable=False)  # pending, completed, failed, refunded
    transaction_id = db.Column(db.String(50), unique=True, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.now(timezone.utc))

    def __repr__(self):
        return f'<Payment {self.transaction_id} - ₹{self.amount}>'