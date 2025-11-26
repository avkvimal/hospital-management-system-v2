from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import jwt
from datetime import datetime, timedelta, timezone
from config import Config
from controllers.extensions import db

from models import User, PatientProfile

auth_bp = Blueprint('auth_bp', __name__)

def encode_access_token(user):
    payload = {
        'exp': datetime.now(timezone.utc) + timedelta(hours=24),
        'iat': datetime.now(timezone.utc),
        'sub': str(user.id),
        'role': user.role
    }
    return jwt.encode(payload, Config.JWT_SECRET_KEY, algorithm='HS256')

@auth_bp.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    required_fields = ['username', 'email', 'password', 'name', 'mobile', 'address', 'pin_code']
    if not all(data.get(field) for field in required_fields):
        return jsonify({'msg': 'Missing fields'}), 400

    if User.query.filter_by(username=data['username']).first():
        return jsonify({'msg': 'Username already exists'}), 409
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'msg': 'Email already exists'}), 409
    
    try:
        pw_hash = generate_password_hash(data['password'])
        new_user = User(
            username=data['username'],
            name=data['name'],
            mobile=data['mobile'],
            email=data['email'],
            password_hash=pw_hash,
            address=data['address'],
            pin_code=data['pin_code'],
            role='patient'  # Public registration is ALWAYS patient
        )
        db.session.add(new_user)
        db.session.flush()

        new_patient_profile = PatientProfile(
            user_id=new_user.id,
            blood_group=data.get('blood_group'), # Optional fields
            created_at=datetime.now(timezone.utc)
        )
        db.session.add(new_patient_profile)

        db.session.commit()
        token = encode_access_token(new_user)
        return jsonify({
            'msg': 'Registration successful', 
            'token': token, 
            'role': 'patient',
            'user_id': new_user.id
        }), 201

    except Exception as e:
        db.session.rollback() # Undo changes if anything fails
        return jsonify({'msg': 'Registration failed', 'error': str(e)}), 500

@auth_bp.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({'msg': 'Username and password required'}), 400

    user = User.query.filter_by(username=username).first()

    if user and check_password_hash(user.password_hash, password):
        
        # Check if user is blacklisted/banned
        if user.is_blacklisted:
            return jsonify({'msg': 'Account has been suspended. Contact Admin.'}), 403

        token = encode_access_token(user)
        
        return jsonify({
            'msg': 'Login successful', 
            'token': token, 
            'role': user.role,
            'user_id': user.id,
            'username': user.username,
            'name': user.name
        }), 200
    
    return jsonify({'msg': 'Invalid credentials'}), 401
