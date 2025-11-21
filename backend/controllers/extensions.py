from flask_sqlalchemy import SQLAlchemy
from flask_core import CORS
from flask_mail import Mail
from flask_jwt_extend import JWTmanager
from celery import Celery
import redis

# Initilization of extension objects
db = SQLAlchemy()
core = CORS()
mail = Mail()
jwt = JWTManager()

celery = Celery(__name__)

redis_cache = redis.Redis()
