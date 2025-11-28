from flask import Flask, jsonify
import os
from config import Config
from utils.celery_utils import make_celery
from controllers.extensions import db, mail, cors
from flask_caching import Cache  # For Redis caching

from routes import auth_bp, patient_bp, doctor_bp, admin_bp
from models import User, Doctor, PatientProfile

from utils.tasks import send_daily_appointment_reminders, generate_monthly_doctor_report

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize Extensions
    db.init_app(app)
    mail.init_app(app)
    cors.init_app(app, resources={r"/*": {"origins": "*"}})

    # Initialize Caching with Redis
    cache = Cache(app, config={
        'CACHE_TYPE': 'redis',
        'CACHE_REDIS_URL': Config.REDIS_URL,
        'CACHE_DEFAULT_TIMEOUT': 300  # 5 minutes default expiry
    })
    app.extensions['cache'] = cache

    # Initialize Celery
    app.extensions["celery"] = make_celery(app)

    # Register Blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(patient_bp)
    app.register_blueprint(doctor_bp)
    app.register_blueprint(admin_bp)

    # Create UPLOAD_FOLDER if not exists
    os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)

    # CRITICAL: Create Database Tables if they don't exist
    with app.app_context():
        db.create_all()
        print("Database tables created.")

    return app

app = create_app()
celery = app.extensions["celery"]

# Import tasks AFTER Celery setup (avoids circular import; at module level)
from utils.tasks import *  # Registers Celery tasks

@app.route('/')
def home():
    return jsonify({
        "message": "Hospital Management System API is Running", 
        "status": "Active"
    })
    
@app.route('/api/test')
def test_connection():
    return jsonify({"message": "Backend is connected to Frontend!"})

if __name__ == '__main__':
    app.run(debug=True, port=5000)

celery.conf.beat_schedule = {
    'daily-reminder-8am': {
        'task': 'tasks.send_daily_appointment_reminders',
        'schedule': 60 * 60 * 24,  # Every 24 hours
        'args': (),
        # Or use crontab: crontab(hour=8, minute=0)
    },
    'monthly-doctor-report': {
        'task': 'tasks.generate_monthly_doctor_report',
        'schedule': 60 * 60 * 24 * 30,  # Approx monthly
        # Better: crontab(day_of_month=1, hour=9, minute=0)
    }
}
celery.conf.timezone = 'Asia/Kolkata'