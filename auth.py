from flask import Blueprint, request, jsonify, current_app
from flask_login import login_user, logout_user, login_required, current_user
from models import db, User, OTPRequest, LoginHistory
from datetime import datetime
from functools import wraps
import jwt
import requests
import logging

logger = logging.getLogger(__name__)

auth_bp = Blueprint('auth', __name__)

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        
        if not token:
            return jsonify({'error': 'Token is missing'}), 401
        
        try:
            token = token.split(' ')[1]  # Remove 'Bearer ' prefix
            data = jwt.decode(token, current_app.config['JWT_SECRET_KEY'], algorithms=['HS256'])
            user = db.session.get(User, data['user_id'])
            if not user:
                return jsonify({'error': 'Invalid token'}), 401
            return f(user, *args, **kwargs)
        except jwt.ExpiredSignatureError:
            return jsonify({'error': 'Token has expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'error': 'Invalid token'}), 401
        except Exception as e:
            logger.error(f"Token validation error: {e}")
            return jsonify({'error': 'Authentication failed'}), 401
    
    return decorated

@auth_bp.route('/signup', methods=['POST'])
def signup():
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        # Validate required fields
        required_fields = ['email', 'password', 'firstName', 'lastName']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'{field} is required'}), 400
        
        # Check if user already exists
        existing_user = User.query.filter_by(email=data['email']).first()
        if existing_user:
            return jsonify({'error': 'Email already registered'}), 409
        
        # Create new user
        user = User(
            email=data['email'].lower().strip(),
            first_name=data['firstName'].strip(),
            last_name=data['lastName'].strip()
        )
        
        # Parse date of birth if provided
        if data.get('dobDay') and data.get('dobMonth') and data.get('dobYear'):
            try:
                user.date_of_birth = datetime(
                    int(data['dobYear']),
                    int(data['dobMonth']),
                    int(data['dobDay'])
                ).date()
            except ValueError as e:
                return jsonify({'error': 'Invalid date of birth'}), 400
        
        user.set_password(data['password'])
        db.session.add(user)
        db.session.flush()  # Get user ID
        
        # Create OTP request
        otp_request = OTPRequest(user.id)
        db.session.add(otp_request)
        db.session.commit()
        
        # Send OTP via email (mock for now)
        logger.info(f"OTP for {user.email}: {otp_request.otp_code}")
        
        # Generate JWT token
        token = jwt.encode(
            {'user_id': user.id, 'email': user.email},
            current_app.config['JWT_SECRET_KEY'],
            algorithm='HS256'
        )
        
        return jsonify({
            'message': 'User created successfully. Please verify your email.',
            'user': user.to_dict(),
            'token': token
        }), 201
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Signup error: {e}")
        return jsonify({'error': 'Failed to create account'}), 500

@auth_bp.route('/verify-otp', methods=['POST'])
def verify_otp():
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        if 'email' not in data or 'otp' not in data:
            return jsonify({'error': 'Email and OTP are required'}), 400
        
        user = User.query.filter_by(email=data['email'].lower().strip()).first()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Get the latest OTP request
        otp_request = OTPRequest.query.filter_by(
            user_id=user.id,
            purpose='email_verification',
            is_used=False
        ).order_by(OTPRequest.created_at.desc()).first()
        
        if not otp_request:
            return jsonify({'error': 'No active OTP request found. Please request a new OTP.'}), 404
        
        if not otp_request.is_valid():
            return jsonify({'error': 'OTP has expired. Please request a new one.'}), 400
        
        if otp_request.otp_code != data['otp'].strip():
            return jsonify({'error': 'Invalid OTP code'}), 400
        
        # Mark OTP as used and verify user
        otp_request.is_used = True
        user.is_verified = True
        db.session.commit()
        
        return jsonify({'message': 'Email verified successfully. You can now log in.'}), 200
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"OTP verification error: {e}")
        return jsonify({'error': 'Failed to verify OTP'}), 500

@auth_bp.route('/resend-otp', methods=['POST'])
def resend_otp():
    try:
        data = request.get_json()
        
        if not data or 'email' not in data:
            return jsonify({'error': 'Email is required'}), 400
        
        user = User.query.filter_by(email=data['email'].lower().strip()).first()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        if user.is_verified:
            return jsonify({'error': 'Email already verified'}), 400
        
        # Create new OTP request
        otp_request = OTPRequest(user.id)
        db.session.add(otp_request)
        db.session.commit()
        
        # Send OTP via email (mock for now)
        logger.info(f"New OTP for {user.email}: {otp_request.otp_code}")
        
        return jsonify({'message': 'OTP sent successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Resend OTP error: {e}")
        return jsonify({'error': 'Failed to resend OTP'}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        if 'email' not in data or 'password' not in data:
            return jsonify({'error': 'Email and password are required'}), 400
        
        user = User.query.filter_by(email=data['email'].lower().strip()).first()
        
        if not user or not user.check_password(data['password']):
            return jsonify({'error': 'Invalid email or password'}), 401
        
        if not user.is_verified:
            return jsonify({'error': 'Please verify your email first'}), 403
        
        # Update last login
        user.last_login = datetime.utcnow()
        
        # Record login history
        login_history = LoginHistory(
            user_id=user.id,
            ip_address=request.remote_addr,
            user_agent=request.headers.get('User-Agent')
        )
        db.session.add(login_history)
        db.session.commit()
        
        # Generate JWT token
        token = jwt.encode(
            {'user_id': user.id, 'email': user.email},
            current_app.config['JWT_SECRET_KEY'],
            algorithm='HS256'
        )
        
        return jsonify({
            'message': 'Login successful',
            'user': user.to_dict(),
            'token': token
        }), 200
        
    except Exception as e:
        logger.error(f"Login error: {e}")
        return jsonify({'error': 'Login failed'}), 500

@auth_bp.route('/google', methods=['POST'])
def google_auth():
    try:
        data = request.get_json()
        
        if not data or 'credential' not in data:
            return jsonify({'error': 'Google credential is required'}), 400
        
        # For testing without Google OAuth
        if current_app.config['DEBUG']:
            # Mock successful Google auth
            email = f"google_user_{datetime.utcnow().timestamp()}@example.com"
            user = User.query.filter_by(email=email).first()
            
            if not user:
                user = User(
                    email=email,
                    google_id=f"google_{datetime.utcnow().timestamp()}",
                    first_name="Google",
                    last_name="User",
                    is_verified=True
                )
                db.session.add(user)
                db.session.commit()
            
            token = jwt.encode(
                {'user_id': user.id, 'email': user.email},
                current_app.config['JWT_SECRET_KEY'],
                algorithm='HS256'
            )
            
            return jsonify({
                'message': 'Google authentication successful',
                'user': user.to_dict(),
                'token': token
            }), 200
        
        # Production Google OAuth verification would go here
        return jsonify({'error': 'Google OAuth not configured'}), 501
        
    except Exception as e:
        logger.error(f"Google auth error: {e}")
        return jsonify({'error': 'Google authentication failed'}), 500

@auth_bp.route('/me', methods=['GET'])
@token_required
def get_current_user(current_user):
    return jsonify({'user': current_user.to_dict()}), 200

@auth_bp.route('/logout', methods=['POST'])
@token_required
def logout(current_user):
    # In a real app, you might want to blacklist the token
    return jsonify({'message': 'Logged out successfully'}), 200