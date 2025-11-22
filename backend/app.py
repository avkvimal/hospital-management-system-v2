from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from config import Configs
from controllers.extensions import db
from routes.auth_routes import auth_bp
from routes.patient_routes import patient_bp
from routes.doctor_routes import doctor_bp
from routes.admin_routes import admin_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Configs)
    CORS(app)
    db.init_app(app)
    app.register_blueprint(auth_bp)
    app.register_blueprint(patient_bp)
    app.register_blueprint(doctor_bp)
    app.register_blueprint(admin_bp)
    return app

app = create_app()

@app.route('/')
def home():
    return '''
    <html>
      <head>
        <title>Hospital Management System</title>
        <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@4.6.2/dist/css/bootstrap.min.css">
      </head>
      <body class="container mt-4">
        <h1>Welcome to Hospital Management System</h1>
        <p>This is the backend API server. Please access the application from the frontend at <a href="http://localhost:8080/">http://localhost:8080/</a>.<br>
        For API endpoints, use proper tools or the frontend application.</p>
      </body>
    </html>
    '''

if __name__ == '__main__':
    app.run(debug=True)
