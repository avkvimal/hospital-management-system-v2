from functools import wraps
from flask import request, jsonify
import jwt
from config import Config
from models import User

def token_required(f):
    """Decorator to protect routes - requires valid JWT token"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        # Check for token in Authorization header
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                token = auth_header.split(" ")[1]  # "Bearer <token>"
            except IndexError:
                return jsonify({'msg': 'Token format invalid'}), 401
        
        if not token:
            return jsonify({'msg': 'Token is missing'}), 401
        
        try:
            # Decode and verify token
            payload = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
            current_user = User.query.get(int(payload['sub']))
            
            if not current_user:
                return jsonify({'msg': 'User not found'}), 401
            
            if current_user.is_blacklisted:
                return jsonify({'msg': 'Account suspended'}), 403
                
        except jwt.ExpiredSignatureError:
            return jsonify({'msg': 'Token has expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'msg': 'Invalid token'}), 401
        
        # Pass current_user to the route function
        return f(current_user, *args, **kwargs)
    
    return decorated


def role_required(*allowed_roles):
    """Decorator to restrict access by role"""
    def decorator(f):
        @wraps(f)
        def decorated_function(current_user, *args, **kwargs):
            if current_user.role not in allowed_roles:
                return jsonify({'msg': 'Access forbidden: Insufficient permissions'}), 403
            return f(current_user, *args, **kwargs)
        return decorated_function
    return decorator