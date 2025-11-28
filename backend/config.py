import os

class Config:
    # General Settings
    SECRET_KEY = os.environ.get("SECRET_KEY", "super-secret-key")

    # Flask-SQLAlchemy Configuration
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        "sqlite:///hospital_management.db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # JWT Configuration
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "super-jwt-key")
    SECURITY_PASSWORD_SALT = os.environ.get("SECURITY_PASSWORD_SALT", "extra-salt")

    # Folder to store patient reports/images (ensure it exists on app start)
    UPLOAD_FOLDER = os.path.join(os.getcwd(), 'static/uploads')

    # Redis Configuration for Caching and Celery
    REDIS_URL = os.environ.get("REDIS_URL", "redis://localhost:6379/0")
    
    # Celery Configuration
    CELERY_BROKER_URL = REDIS_URL
    CELERY_RESULT_BACKEND = REDIS_URL
    CELERY_ACCEPT_CONTENT = ['json']
    CELERY_TASK_SERIALIZER = 'json'
    CELERY_RESULT_SERIALIZER = 'json'
    CELERY_TIMEZONE = 'Asia/Kolkata'

    # Mail Configuration (Gmail SMTP with TLS)
    MAIL_SERVER = 'smtp.gmail.com'
    MAIL_PORT = 587
    MAIL_USE_TLS = True
    MAIL_USE_SSL = False  # TLS requires SSL=False
    MAIL_USERNAME = os.environ.get('EMAIL_USER')  # e.g., yourapp@gmail.com
    MAIL_PASSWORD = os.environ.get('EMAIL_PASS')  # App password for Gmail
    MAIL_DEFAULT_SENDER = os.environ.get('EMAIL_USER', 'noreply@hms.local')  # Default sender

    # Additional for Caching (Flask-Caching with Redis)
    CACHE_TYPE = 'redis'
    CACHE_REDIS_URL = REDIS_URL
    CACHE_DEFAULT_TIMEOUT = 300  # 5 minutes