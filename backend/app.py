#from models import User, DoctorProfile, PatientProfile, Department, Appointment, Treatment, Payment
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from config import Configs
from controllers.extensions import db
from routes.auth_routes import auth_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Configs)
    CORS(app)
    db.init_app(app)
    app.register_blueprint(auth_bp)
    #app.register_blueprint()
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
