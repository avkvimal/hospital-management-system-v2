import os

class Configs:
    # General Settings
    SECRET_KEY = os.environ.get("SECRET_KEY", "super-secret-key")

    # Flask-SQLAlchemy Configuration
    SQLALCHEMY_DATABASE_URI =os.environ.get(
        "DAtABASE_URL",
        "sqlite:///hospital_management.db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    #JWT configuration
    JWT_SECRET_KEY = os.environ.get("JWT_SECURITY_KEY", "super-jwt-key")
    SECURITY_PASSWORD_SALT = os.environ.get("SECURITY_PASSWORD_SALT", "extra-salt")

    #Redis Configuration for Caching and Cerlery
    REDIS_URL =os.environ.get("REDIS_URL", "redis://localhost:6379/0")
    
    # Cerely Configuration
    CERELY_BROKER_URL = REDIS_URL
    CERELY_RESULT_BACKEND = REDIS_URL
    CERELY_ACCEPT_CONTENT = ['json']
    CERELY_TASK_SERIALIZER = 'json'
    CERELY_TIMEZONE = 'Asia/Kolkata'

    # Other Configurations
    SESSION_TYPE = "filesystem"
    SESSION_PERMANENT = False
    SESSION_USE_SIGNER = True

    