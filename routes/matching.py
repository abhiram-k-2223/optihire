from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from database import JobPosting, Resume, Application, MatchScore, User, get_session, close_session
from models import get_matcher
import numpy as np

matching_bp = Blueprint('matching', __name__, url_prefix='/api/match')

@matching_bp.route('', methods=['POST'])
@jwt_required()
def match_resume_to_job():
    """Match a resume to a specific job."""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data.get('resume_id') or not data.get('job_id'):
            return jsonify({'error': 'resume_id and job_id required'}), 400
        
        session = get_session()
        
        try:
            # Get resume and job
            resume = session.query(Resume).filter_by(id=data['resume_id']).first()
            job = session.query(JobPosting).filter_by(id=data['job_id']).first()
            
            if not resume or not job:
                return jsonify({'error': 'Resume or job not found'}), 404
            
            # Get matcher
            matcher = get_matcher()
            
            # Perform matching
            match_result = matcher.match_resume_to_job(
                resume.parsed_data,
                job.to_dict()
            )
            
            # Check if match score already exists
            existing_score = session.query(MatchScore).filter_by(
                resume_id=resume.id,
                job_id=job.id
            ).first()
            
            if existing_score:
                # Update existing
                existing_score.similarity_score = match_result['similarity_score']
                existing_score.skill_breakdown = match_result['skill_breakdown']
            else:
                # Create new match score
                match_score = MatchScore(
                    resume_id=resume.id,
                    job_id=job.id,
                    similarity_score=match_result['similarity_score'],
                    skill_breakdown=match_result['skill_breakdown']
                )
                session.add(match_score)
            
            session.commit()
            
            return jsonify({
                'match_score': match_result['similarity_score'],
                'skill_breakdown': match_result['skill_breakdown'],
                'resume_id': resume.id,
                'job_id': job.id
            }), 200
        
        finally:
            close_session(session)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@matching_bp.route('/jobs/<int:job_id>/candidates', methods=['GET'])
@jwt_required()
def get_ranked_candidates(job_id):
    """Get ranked candidates for a job."""
    try:
        user_id = get_jwt_identity()
        session = get_session()
        
        try:
            # Get job
            job = session.query(JobPosting).filter_by(id=job_id).first()
            
            if not job:
                return jsonify({'error': 'Job not found'}), 404
            
            # Verify user is the recruiter
            if job.recruiter_id != user_id:
                return jsonify({'error': 'Not authorized'}), 403
            
            # Get all match scores for this job, ordered by similarity
            match_scores = session.query(MatchScore).filter_by(job_id=job_id).order_by(
                MatchScore.similarity_score.desc()
            ).all()
            
            # Build response with candidate details
            candidates = []
            for match in match_scores:
                resume = session.query(Resume).filter_by(id=match.resume_id).first()
                candidate = session.query(User).filter_by(id=resume.candidate_id).first()
                
                candidates.append({
                    'candidate_id': candidate.id,
                    'candidate_name': candidate.full_name,
                    'candidate_email': candidate.email,
                    'resume_id': resume.id,
                    'similarity_score': match.similarity_score,
                    'skill_breakdown': match.skill_breakdown,
                    'experience_years': resume.experience_years,
                    'skills': resume.skills,
                    'matched_at': match.created_at.isoformat() if match.created_at else None
                })
            
            return jsonify({
                'job_id': job_id,
                'job_title': job.title,
                'candidates': candidates,
                'total_candidates': len(candidates)
            }), 200
        
        finally:
            close_session(session)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@matching_bp.route('/candidates/<int:resume_id>/score-breakdown', methods=['GET'])
@jwt_required()
def get_score_breakdown(resume_id):
    """Get explainable AI score breakdown for a resume."""
    try:
        user_id = get_jwt_identity()
        job_id = request.args.get('job_id')
        
        if not job_id:
            return jsonify({'error': 'job_id query parameter required'}), 400
        
        session = get_session()
        
        try:
            # Get match score
            match_score = session.query(MatchScore).filter_by(
                resume_id=resume_id,
                job_id=job_id
            ).first()
            
            if not match_score:
                return jsonify({'error': 'Match score not found'}), 404
            
            # Get resume and job details
            resume = session.query(Resume).filter_by(id=resume_id).first()
            job = session.query(JobPosting).filter_by(id=job_id).first()
            
            # Build detailed breakdown
            breakdown = {
                'overall_score': match_score.similarity_score,
                'score_percentage': match_score.similarity_score * 100,
                'skill_breakdown': match_score.skill_breakdown,
                'resume_details': {
                    'total_skills': len(resume.skills.get('technical', [])) if resume.skills else 0,
                    'experience_years': resume.experience_years,
                    'education': resume.education
                },
                'job_details': {
                    'title': job.title,
                    'required_skills': job.required_skills,
                    'experience_level': job.experience_level
                },
                'recommendations': self._generate_recommendations(match_score.skill_breakdown)
            }
            
            return jsonify(breakdown), 200
        
        finally:
            close_session(session)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def _generate_recommendations(skill_breakdown):
    """Generate recommendations based on skill breakdown."""
    recommendations = []
    
    missing_skills = skill_breakdown.get('missing_skills', [])
    if missing_skills:
        recommendations.append({
            'type': 'skill_gap',
            'message': f"Focus on developing: {', '.join(missing_skills[:3])}",
            'priority': 'high'
        })
    
    matched_skills = skill_breakdown.get('matched_skills', [])
    if matched_skills:
        recommendations.append({
            'type': 'strength',
            'message': f"Strong match in: {', '.join(matched_skills[:3])}",
            'priority': 'positive'
        })
    
    skill_match_pct = skill_breakdown.get('skill_match_percentage', 0)
    if skill_match_pct < 50:
        recommendations.append({
            'type': 'improvement',
            'message': 'Consider gaining more experience with the required technologies',
            'priority': 'medium'
        })
    
    return recommendations


@matching_bp.route('/bulk-match', methods=['POST'])
@jwt_required()
def bulk_match():
    """Match multiple resumes to a job at once."""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data.get('job_id'):
            return jsonify({'error': 'job_id required'}), 400
        
        session = get_session()
        
        try:
            # Get job
            job = session.query(JobPosting).filter_by(id=data['job_id']).first()
            
            if not job:
                return jsonify({'error': 'Job not found'}), 404
            
            # Verify ownership
            if job.recruiter_id != user_id:
                return jsonify({'error': 'Not authorized'}), 403
            
            # Get all resumes (or specified ones)
            if data.get('resume_ids'):
                resumes = session.query(Resume).filter(Resume.id.in_(data['resume_ids'])).all()
            else:
                # Get all applications for this job
                applications = session.query(Application).filter_by(job_id=job.id).all()
                resume_ids = [app.resume_id for app in applications]
                resumes = session.query(Resume).filter(Resume.id.in_(resume_ids)).all()
            
            if not resumes:
                return jsonify({'error': 'No resumes found to match'}), 404
            
            # Get matcher
            matcher = get_matcher()
            job_dict = job.to_dict()
            
            # Match all resumes
            results = []
            for resume in resumes:
                match_result = matcher.match_resume_to_job(resume.parsed_data, job_dict)
                
                # Save or update match score
                existing = session.query(MatchScore).filter_by(
                    resume_id=resume.id,
                    job_id=job.id
                ).first()
                
                if existing:
                    existing.similarity_score = match_result['similarity_score']
                    existing.skill_breakdown = match_result['skill_breakdown']
                else:
                    match_score = MatchScore(
                        resume_id=resume.id,
                        job_id=job.id,
                        similarity_score=match_result['similarity_score'],
                        skill_breakdown=match_result['skill_breakdown']
                    )
                    session.add(match_score)
                
                results.append({
                    'resume_id': resume.id,
                    'score': match_result['similarity_score']
                })
            
            session.commit()
            
            # Sort by score
            results.sort(key=lambda x: x['score'], reverse=True)
            
            return jsonify({
                'job_id': job.id,
                'matched_count': len(results),
                'results': results
            }), 200
        
        finally:
            close_session(session)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
