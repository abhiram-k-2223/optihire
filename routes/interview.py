from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from database import Interview, Resume, JobPosting, User, get_session, close_session
from models import get_generator

interview_bp = Blueprint('interview', __name__, url_prefix='/api/interview')

@interview_bp.route('/generate', methods=['POST'])
@jwt_required()
def generate_interview():
    """Generate interview questions for a candidate."""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data.get('resume_id'):
            return jsonify({'error': 'resume_id required'}), 400
        
        session = get_session()
        
        try:
            # Get resume
            resume = session.query(Resume).filter_by(id=data['resume_id']).first()
            
            if not resume:
                return jsonify({'error': 'Resume not found'}), 404
            
            # Get job if provided
            job = None
            if data.get('job_id'):
                job = session.query(JobPosting).filter_by(id=data['job_id']).first()
            
            # Get generator
            generator = get_generator()
            
            # Generate questions
            num_questions = data.get('num_questions', 5)
            result = generator.generate_questions(
                resume.parsed_data,
                job.to_dict() if job else None,
                num_questions
            )
            
            # Save interview record
            interview = Interview(
                resume_id=resume.id,
                job_id=job.id if job else None,
                questions=result['questions'],
                difficulty=result['difficulty'],
                topics=result['topics']
            )
            
            session.add(interview)
            session.commit()
            
            return jsonify({
                'interview_id': interview.id,
                'questions': result['questions'],
                'difficulty': result['difficulty'],
                'topics': result['topics'],
                'num_questions': result['num_questions']
            }), 201
        
        finally:
            close_session(session)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@interview_bp.route('/<int:interview_id>', methods=['GET'])
@jwt_required()
def get_interview(interview_id):
    """Get interview questions."""
    try:
        user_id = get_jwt_identity()
        session = get_session()
        
        try:
            interview = session.query(Interview).filter_by(id=interview_id).first()
            
            if not interview:
                return jsonify({'error': 'Interview not found'}), 404
            
            # Check authorization
            resume = session.query(Resume).filter_by(id=interview.resume_id).first()
            user = session.query(User).filter_by(id=user_id).first()
            
            # Candidate owns resume or recruiter
            if resume.candidate_id != user_id and user.role != 'recruiter':
                return jsonify({'error': 'Not authorized'}), 403
            
            return jsonify({
                'interview': interview.to_dict()
            }), 200
        
        finally:
            close_session(session)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@interview_bp.route('/<int:interview_id>/feedback', methods=['POST'])
@jwt_required()
def submit_feedback(interview_id):
    """Submit feedback for interview (recruiter only)."""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        session = get_session()
        
        try:
            # Verify user is recruiter
            user = session.query(User).filter_by(id=user_id).first()
            if not user or user.role != 'recruiter':
                return jsonify({'error': 'Only recruiters can submit feedback'}), 403
            
            interview = session.query(Interview).filter_by(id=interview_id).first()
            
            if not interview:
                return jsonify({'error': 'Interview not found'}), 404
            
            # Update feedback
            interview.feedback = data.get('feedback', '')
            session.commit()
            
            return jsonify({
                'message': 'Feedback submitted successfully',
                'interview': interview.to_dict()
            }), 200
        
        finally:
            close_session(session)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@interview_bp.route('/resume/<int:resume_id>', methods=['GET'])
@jwt_required()
def get_resume_interviews(resume_id):
    """Get all interviews for a resume."""
    try:
        user_id = get_jwt_identity()
        session = get_session()
        
        try:
            resume = session.query(Resume).filter_by(id=resume_id).first()
            
            if not resume:
                return jsonify({'error': 'Resume not found'}), 404
            
            # Check authorization
            user = session.query(User).filter_by(id=user_id).first()
            if resume.candidate_id != user_id and user.role != 'recruiter':
                return jsonify({'error': 'Not authorized'}), 403
            
            interviews = session.query(Interview).filter_by(resume_id=resume_id).order_by(
                Interview.created_at.desc()
            ).all()
            
            return jsonify({
                'interviews': [interview.to_dict() for interview in interviews],
                'count': len(interviews)
            }), 200
        
        finally:
            close_session(session)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
