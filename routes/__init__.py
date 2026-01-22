# Routes package
from routes.auth import auth_bp
from routes.jobs import jobs_bp
from routes.resumes import resumes_bp
from routes.matching import matching_bp
from routes.interview import interview_bp

__all__ = [
    'auth_bp', 'jobs_bp', 'resumes_bp', 'matching_bp', 'interview_bp'
]
