from flask import Flask, jsonify, render_template
from config import Config
from utils.celery_utils import make_celery
from controllers.extensions import db , mail, cors

from routes import auth_bp, patient_bp, doctor_bp, admin_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize Extensions
    db.init_app(app)
    mail.init_app(app)
    cors.init_app(app, resources={r"/*": {"origins": "*"}})

    # Initialize Celery
    app.extensions["celery"] = make_celery(app)

    # Register Blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(patient_bp)
    app.register_blueprint(doctor_bp)
    app.register_blueprint(admin_bp)

    # CRITICAL: Create Database Tables if they don't exist
    with app.app_context():
        db.create_all()
        print("Database tables created.")

    return app

app = create_app()
celery = app.extensions["celery"]

@app.route('/')
def home():
    return render_template('index.html')
    
@app.route('/api/test')
def test_connection():
    return jsonify({"message": "Backend is connected to Frontend!"})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
