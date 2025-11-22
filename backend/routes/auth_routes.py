from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import jwt
from datetime import datetime, timedelta, timezone
from config import Configs
from controllers.extensions import db
from models import User

auth_bp = Blueprint('auth_bp', __name__)

def encode_access_token(user):
    payload = {
        'exp': datetime.now(timezone.utc) + timedelta(hours=2),
        'iat': datetime.now(timezone.utc),
        'sub': user.id,
        'role': user.role
    }
    return jwt.encode(payload, Configs.JWT_SECRET_KEY, algorithm='HS256')

@auth_bp.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    if not all([data.get('username'), data.get('email'), data.get('password'), data.get('name'), data.get('mobile'), data.get('address'), data.get('pin_code')]):
        return jsonify({'msg': 'Missing fields'}), 400

    if User.query.filter_by(username=data['username']).first():
        return jsonify({'msg': 'Username already exists'}), 409
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'msg': 'Email already exists'}), 409

    pw_hash = generate_password_hash(data['password'])
    patient = User(
        username=data['username'],
        name=data['name'],
        mobile=data['mobile'],
        email=data['email'],
        password_hash=pw_hash,
        address=data['address'],
        pin_code=data['pin_code'],
        role='patient'
    )
    db.session.add(patient)
    db.session.commit()

    token = encode_access_token(patient)
    return jsonify({'msg': 'Registration successful', 'token': token, 'role': 'patient'}), 201

@auth_bp.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    user = User.query.filter_by(username=data.get('username')).first()
    if user and check_password_hash(user.password_hash, data.get('password')):
        token = encode_access_token(user)
        return jsonify({'msg': 'Login successful', 'token': token, 'role': user.role}), 200
    else:
        return jsonify({'msg': 'Invalid credentials'}), 401
