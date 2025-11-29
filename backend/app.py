from flask import Flask, jsonify
import os
from config import Config
from flask_jwt_extended import JWTManager
from utils.celery_utils import make_celery
from controllers.extensions import db, mail, cors, limiter
from flask_caching import Cache  # For Redis caching
from celery.schedules import crontab # Import crontab

from routes import auth_bp, patient_bp, doctor_bp, admin_bp
from models import User, Doctor, PatientProfile

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize Extensions
    db.init_app(app)
    mail.init_app(app)
    cors.init_app(app, resources={r"/*": {"origins": "*"}})
    limiter.init_app(app)
    
    # Initialize JWT
    jwt = JWTManager(app)

    # Initialize Caching with Redis
    cache = Cache(app, config={
        'CACHE_TYPE': 'redis',
        'CACHE_REDIS_URL': Config.REDIS_URL,
        'CACHE_DEFAULT_TIMEOUT': 300  # 5 minutes default expiry
    })
    app.extensions['cache'] = cache

    # Initialize Celery
    app.extensions["celery"] = make_celery(app)
    # Get the celery instance reference
    celery_app = app.extensions["celery"]

    # Configure Celery Beat Schedule within the factory or at module level AFTER definition
    celery_app.conf.beat_schedule = {
        'daily-reminder-8am': {
            # Ensure task name is correct, likely 'utils.tasks.send_daily_appointment_reminders'
            'task': 'utils.tasks.send_daily_appointment_reminders', 
            'schedule': crontab(hour=8, minute=0), # Use crontab for accuracy
            'args': (),
        },
        'monthly-doctor-report': {
            # Ensure task name is correct, likely 'utils.tasks.generate_monthly_doctor_report'
            'task': 'utils.tasks.generate_monthly_doctor_report',
            'schedule': crontab(day_of_month=1, hour=9, minute=0), # Run on the 1st of the month
        }
    }
    celery_app.conf.timezone = 'Asia/Kolkata'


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
        
        # Pre-create Admin user programmatically
        from werkzeug.security import generate_password_hash
        admin = User.query.filter_by(role='admin').first()
        if not admin:
            admin_user = User(
                username='admin',
                email='admin@hospital.com',
                password_hash=generate_password_hash('admin123'),
                role='admin'
            )
            db.session.add(admin_user)
            db.session.commit()
            print("Admin user created successfully.")
        else:
            print("Admin user already exists.")

    return app

# Module Level Execution 

app = create_app()
# Celery is configured within create_app(), so we just get the reference
celery = app.extensions["celery"] 

# Import tasks AFTER Celery setup (avoids circular import; at module level)
# This imports and registers tasks with the celery app instance configured above
from utils.tasks import *  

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

