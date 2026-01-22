from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from database import User, get_session, close_session
from sqlalchemy.exc import IntegrityError

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

@auth_bp.route('/register', methods=['POST'])
def register():
    """Register a new user."""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['email', 'password', 'full_name', 'role']
        if not all(field in data for field in required_fields):
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Validate role
        if data['role'] not in ['recruiter', 'candidate']:
            return jsonify({'error': 'Invalid role. Must be recruiter or candidate'}), 400
        
        # Create session
        session = get_session()
        
        try:
            # Check if user exists
            existing_user = session.query(User).filter_by(email=data['email']).first()
            if existing_user:
                return jsonify({'error': 'Email already registered'}), 409
            
            # Create new user
            user = User(
                email=data['email'],
                full_name=data['full_name'],
                role=data['role'],
                company=data.get('company')
            )
            user.set_password(data['password'])
            
            session.add(user)
            session.commit()
            
            # Generate JWT token
            access_token = create_access_token(identity=user.id)
            
            return jsonify({
                'message': 'User registered successfully',
                'user': user.to_dict(),
                'access_token': access_token
            }), 201
        
        except IntegrityError:
            session.rollback()
            return jsonify({'error': 'Email already exists'}), 409
        
        finally:
            close_session(session)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@auth_bp.route('/login', methods=['POST'])
def login():
    """Login user and return JWT token."""
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data.get('email') or not data.get('password'):
            return jsonify({'error': 'Email and password required'}), 400
        
        session = get_session()
        
        try:
            # Find user
            user = session.query(User).filter_by(email=data['email']).first()
            
            if not user or not user.check_password(data['password']):
                return jsonify({'error': 'Invalid email or password'}), 401
            
            # Generate JWT token
            access_token = create_access_token(identity=user.id)
            
            return jsonify({
                'message': 'Login successful',
                'user': user.to_dict(),
                'access_token': access_token
            }), 200
        
        finally:
            close_session(session)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@auth_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    """Get current user profile."""
    try:
        user_id = get_jwt_identity()
        session = get_session()
        
        try:
            user = session.query(User).filter_by(id=user_id).first()
            
            if not user:
                return jsonify({'error': 'User not found'}), 404
            
            return jsonify({
                'user': user.to_dict()
            }), 200
        
        finally:
            close_session(session)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@auth_bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    """Update user profile."""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        session = get_session()
        
        try:
            user = session.query(User).filter_by(id=user_id).first()
            
            if not user:
                return jsonify({'error': 'User not found'}), 404
            
            # Update allowed fields
            if 'full_name' in data:
                user.full_name = data['full_name']
            if 'company' in data:
                user.company = data['company']
            
            session.commit()
            
            return jsonify({
                'message': 'Profile updated successfully',
                'user': user.to_dict()
            }), 200
        
        finally:
            close_session(session)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
