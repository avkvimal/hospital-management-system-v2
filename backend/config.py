import os

class Config:
    # General Settings
    SECRET_KEY = os.environ.get("SECRET_KEY", "super-secret-key")

    # Flask-SQLAlchemy Configuration
    SQLALCHEMY_DATABASE_URI =os.environ.get(
        "DATABASE_URL",
        "sqlite:///hospital_management.db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    #JWT configuration
    JWT_SECRET_KEY = os.environ.get("JWT_SECURITY_KEY", "super-jwt-key")
    SECURITY_PASSWORD_SALT = os.environ.get("SECURITY_PASSWORD_SALT", "extra-salt")

    # Folder to store patient reports/images
    UPLOAD_FOLDER = os.path.join(os.getcwd(), 'static/uploads')

    #Redis Configuration for Caching and Cerlery
    REDIS_URL =os.environ.get("REDIS_URL", "redis://localhost:6379/0")
    
    # Cerely Configuration
    CELERY_BROKER_URL = REDIS_URL
    CELERY_RESULT_BACKEND = REDIS_URL
    CELERY_ACCEPT_CONTENT = ['json']
    CELERY_TASK_SERIALIZER = 'json'
    CELERY_TIMEZONE = 'Asia/Kolkata'

    # Mail Configuration
    MAIL_SERVER = 'smtp.googlemail.com'
    MAIL_PORT = 587
    MAIL_USE_TLS = True
    MAIL_USERNAME = os.environ.get('EMAIL_USER')
    MAIL_PASSWORD = os.environ.get('EMAIL_PASS')

    