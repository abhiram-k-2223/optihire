import os
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.utils import secure_filename
from database import Resume, User, get_session, close_session
from models import get_parser, get_matcher

resumes_bp = Blueprint('resumes', __name__, url_prefix='/api/resumes')

def allowed_file(filename):
    """Check if file extension is allowed."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']

@resumes_bp.route('/upload', methods=['POST'])
@jwt_required()
def upload_resume():
    """Upload and parse resume."""
    try:
        user_id = get_jwt_identity()
        
        # Check if file is present
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Only PDF and DOCX allowed'}), 400
        
        session = get_session()
        
        try:
            # Verify user is candidate
            user = session.query(User).filter_by(id=user_id).first()
            if not user:
                return jsonify({'error': 'User not found'}), 404
            
            # Save file
            filename = secure_filename(file.filename)
            file_ext = filename.rsplit('.', 1)[1].lower()
            unique_filename = f"{user_id}_{filename}"
            file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_filename)
            
            # Ensure upload directory exists
            os.makedirs(current_app.config['UPLOAD_FOLDER'], exist_ok=True)
            file.save(file_path)
            
            # Parse resume
            parser = get_parser()
            parsed_data = parser.parse(file_path, file_ext)
            
            # Generate embedding
            matcher = get_matcher()
            resume_text = matcher.prepare_resume_text(parsed_data)
            embedding = matcher.generate_embedding(resume_text)
            
            # Create resume record
            resume = Resume(
                candidate_id=user_id,
                filename=filename,
                file_path=file_path,
                file_type=file_ext,
                raw_text=parsed_data.get('raw_text'),
                parsed_data=parsed_data,
                skills=parsed_data.get('skills'),
                experience_years=parsed_data.get('experience_years'),
                education=parsed_data.get('education'),
                certifications=parsed_data.get('certifications'),
                embedding=embedding.tolist()
            )
            
            session.add(resume)
            session.commit()
            
            return jsonify({
                'message': 'Resume uploaded and parsed successfully',
                'resume': resume.to_dict()
            }), 201
        
        except Exception as e:
            # Clean up file if parsing failed
            if os.path.exists(file_path):
                os.remove(file_path)
            raise e
        
        finally:
            close_session(session)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@resumes_bp.route('/<int:resume_id>', methods=['GET'])
@jwt_required()
def get_resume(resume_id):
    """Get resume by ID."""
    try:
        user_id = get_jwt_identity()
        session = get_session()
        
        try:
            resume = session.query(Resume).filter_by(id=resume_id).first()
            
            if not resume:
                return jsonify({'error': 'Resume not found'}), 404
            
            # Check authorization (candidate owns it or recruiter viewing)
            user = session.query(User).filter_by(id=user_id).first()
            if resume.candidate_id != user_id and user.role != 'recruiter':
                return jsonify({'error': 'Not authorized'}), 403
            
            return jsonify({
                'resume': resume.to_dict()
            }), 200
        
        finally:
            close_session(session)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@resumes_bp.route('/<int:resume_id>/analysis', methods=['GET'])
@jwt_required()
def get_resume_analysis(resume_id):
    """Get detailed skill analysis for resume."""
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
            
            # Build analysis
            analysis = {
                'total_skills': len(resume.skills.get('technical', [])) if resume.skills else 0,
                'technical_skills': resume.skills.get('technical', []) if resume.skills else [],
                'soft_skills': resume.skills.get('soft', []) if resume.skills else [],
                'experience_years': resume.experience_years,
                'education_count': len(resume.education) if resume.education else 0,
                'certifications_count': len(resume.certifications) if resume.certifications else 0,
                'skill_categories': {}
            }
            
            # Categorize skills if available
            if resume.skills and resume.skills.get('technical'):
                tech_skills = resume.skills['technical']
                
                # Simple categorization (can be enhanced)
                categories = {
                    'Programming Languages': ['python', 'java', 'javascript', 'typescript', 'c++', 'c#'],
                    'Frameworks': ['react', 'angular', 'vue', 'django', 'flask', 'spring'],
                    'Databases': ['sql', 'postgresql', 'mysql', 'mongodb', 'redis'],
                    'Cloud & DevOps': ['aws', 'azure', 'gcp', 'docker', 'kubernetes'],
                    'AI & ML': ['machine learning', 'deep learning', 'nlp', 'tensorflow', 'pytorch']
                }
                
                for category, keywords in categories.items():
                    matched = [skill for skill in tech_skills if skill.lower() in keywords]
                    if matched:
                        analysis['skill_categories'][category] = matched
            
            return jsonify({
                'analysis': analysis
            }), 200
        
        finally:
            close_session(session)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@resumes_bp.route('/<int:resume_id>', methods=['DELETE'])
@jwt_required()
def delete_resume(resume_id):
    """Delete resume (owner only)."""
    try:
        user_id = get_jwt_identity()
        session = get_session()
        
        try:
            resume = session.query(Resume).filter_by(id=resume_id).first()
            
            if not resume:
                return jsonify({'error': 'Resume not found'}), 404
            
            # Verify ownership
            if resume.candidate_id != user_id:
                return jsonify({'error': 'Not authorized'}), 403
            
            # Delete file
            if os.path.exists(resume.file_path):
                os.remove(resume.file_path)
            
            session.delete(resume)
            session.commit()
            
            return jsonify({
                'message': 'Resume deleted successfully'
            }), 200
        
        finally:
            close_session(session)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@resumes_bp.route('/my-resumes', methods=['GET'])
@jwt_required()
def get_my_resumes():
    """Get all resumes for current user."""
    try:
        user_id = get_jwt_identity()
        session = get_session()
        
        try:
            resumes = session.query(Resume).filter_by(candidate_id=user_id).order_by(Resume.created_at.desc()).all()
            
            return jsonify({
                'resumes': [resume.to_dict() for resume in resumes],
                'count': len(resumes)
            }), 200
        
        finally:
            close_session(session)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
