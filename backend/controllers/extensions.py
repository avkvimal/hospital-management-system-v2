from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from flask_mail import Mail
from flask_jwt_extended import JWTManager
from celery import Celery
import redis

# Initilization of extension objects
db = SQLAlchemy()
cors = CORS()
mail = Mail()
jwt = JWTManager()

celery = Celery(__name__)

redis_cache = redis.Redis()
