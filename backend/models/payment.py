from datetime import datetime, timezone
from controllers.extensions import db, cache

class Payment(db.Model):
    """Payment model for appointment billing"""
    
    __tablename__ = 'payments'

    id = db.Column(db.Integer, primary_key=True)
    
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointments.id'), nullable=False)


    amount = db.Column(db.Numeric(10,2), nullable=False) 
    
    payment_method = db.Column(db.String(20), default='online', nullable=False) # online, cash, card
    status = db.Column(db.String(20), default='pending', nullable=False) # pending, completed, failed, refunded
    transaction_id = db.Column(db.String(50), unique=True, nullable=True)
    
    # Lambda for ensuring time is captured at moment of insertion
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return f'<Payment {self.transaction_id} - ₹{self.amount}>'