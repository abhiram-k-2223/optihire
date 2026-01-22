from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from database import JobPosting, User, get_session, close_session
from models import get_matcher
import json

jobs_bp = Blueprint('jobs', __name__, url_prefix='/api/jobs')

@jobs_bp.route('', methods=['GET'])
def get_jobs():
    """Get all job postings (with optional filters)."""
    try:
        session = get_session()
        
        try:
            # Get query parameters for filtering
            status = request.args.get('status', 'active')
            department = request.args.get('department')
            location = request.args.get('location')
            
            # Build query
            query = session.query(JobPosting)
            
            if status:
                query = query.filter(JobPosting.status == status)
            if department:
                query = query.filter(JobPosting.department == department)
            if location:
                query = query.filter(JobPosting.location.ilike(f'%{location}%'))
            
            jobs = query.order_by(JobPosting.created_at.desc()).all()
            
            return jsonify({
                'jobs': [job.to_dict() for job in jobs],
                'count': len(jobs)
            }), 200
        
        finally:
            close_session(session)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@jobs_bp.route('/<int:job_id>', methods=['GET'])
def get_job(job_id):
    """Get single job posting by ID."""
    try:
        session = get_session()
        
        try:
            job = session.query(JobPosting).filter_by(id=job_id).first()
            
            if not job:
                return jsonify({'error': 'Job not found'}), 404
            
            return jsonify({
                'job': job.to_dict()
            }), 200
        
        finally:
            close_session(session)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@jobs_bp.route('', methods=['POST'])
@jwt_required()
def create_job():
    """Create a new job posting (recruiter only)."""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        session = get_session()
        
        try:
            # Verify user is recruiter
            user = session.query(User).filter_by(id=user_id).first()
            if not user or user.role != 'recruiter':
                return jsonify({'error': 'Only recruiters can create jobs'}), 403
            
            # Validate required fields
            required_fields = ['title', 'description']
            if not all(field in data for field in required_fields):
                return jsonify({'error': 'Missing required fields'}), 400
            
            # Create job posting
            job = JobPosting(
                recruiter_id=user_id,
                title=data['title'],
                department=data.get('department'),
                location=data.get('location'),
                description=data['description'],
                requirements=data.get('requirements'),
                required_skills=data.get('required_skills', []),
                experience_level=data.get('experience_level'),
                status=data.get('status', 'active')
            )
            
            # Generate embedding if matcher is available
            try:
                matcher = get_matcher()
                job_text = matcher.prepare_job_text(data)
                embedding = matcher.generate_embedding(job_text)
                job.embedding = embedding.tolist()
            except Exception as e:
                print(f"Warning: Could not generate job embedding: {e}")
            
            session.add(job)
            session.commit()
            
            return jsonify({
                'message': 'Job created successfully',
                'job': job.to_dict()
            }), 201
        
        finally:
            close_session(session)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@jobs_bp.route('/<int:job_id>', methods=['PUT'])
@jwt_required()
def update_job(job_id):
    """Update job posting (owner only)."""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        session = get_session()
        
        try:
            job = session.query(JobPosting).filter_by(id=job_id).first()
            
            if not job:
                return jsonify({'error': 'Job not found'}), 404
            
            # Verify ownership
            if job.recruiter_id != user_id:
                return jsonify({'error': 'Not authorized to update this job'}), 403
            
            # Update fields
            if 'title' in data:
                job.title = data['title']
            if 'department' in data:
                job.department = data['department']
            if 'location' in data:
                job.location = data['location']
            if 'description' in data:
                job.description = data['description']
            if 'requirements' in data:
                job.requirements = data['requirements']
            if 'required_skills' in data:
                job.required_skills = data['required_skills']
            if 'experience_level' in data:
                job.experience_level = data['experience_level']
            if 'status' in data:
                job.status = data['status']
            
            # Regenerate embedding if content changed
            if any(key in data for key in ['description', 'requirements', 'required_skills']):
                try:
                    matcher = get_matcher()
                    job_dict = job.to_dict()
                    job_dict.update(data)
                    job_text = matcher.prepare_job_text(job_dict)
                    embedding = matcher.generate_embedding(job_text)
                    job.embedding = embedding.tolist()
                except Exception as e:
                    print(f"Warning: Could not regenerate job embedding: {e}")
            
            session.commit()
            
            return jsonify({
                'message': 'Job updated successfully',
                'job': job.to_dict()
            }), 200
        
        finally:
            close_session(session)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@jobs_bp.route('/<int:job_id>', methods=['DELETE'])
@jwt_required()
def delete_job(job_id):
    """Delete job posting (owner only)."""
    try:
        user_id = get_jwt_identity()
        session = get_session()
        
        try:
            job = session.query(JobPosting).filter_by(id=job_id).first()
            
            if not job:
                return jsonify({'error': 'Job not found'}), 404
            
            # Verify ownership
            if job.recruiter_id != user_id:
                return jsonify({'error': 'Not authorized to delete this job'}), 403
            
            session.delete(job)
            session.commit()
            
            return jsonify({
                'message': 'Job deleted successfully'
            }), 200
        
        finally:
            close_session(session)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
