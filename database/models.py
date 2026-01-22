from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Text, Float, DateTime, ForeignKey, Boolean, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
from werkzeug.security import generate_password_hash, check_password_hash

Base = declarative_base()

class User(Base):
    """User model for both recruiters and candidates."""
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    email = Column(String(120), unique=True, nullable=False, index=True)
    password_hash = Column(String(256), nullable=False)
    full_name = Column(String(100), nullable=False)
    role = Column(String(20), nullable=False)  # 'recruiter' or 'candidate'
    company = Column(String(100), nullable=True)  # For recruiters
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    resumes = relationship('Resume', back_populates='candidate', cascade='all, delete-orphan')
    applications = relationship('Application', back_populates='candidate', cascade='all, delete-orphan')
    
    def set_password(self, password):
        """Hash and set password."""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verify password."""
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        """Convert to dictionary."""
        return {
            'id': self.id,
            'email': self.email,
            'full_name': self.full_name,
            'role': self.role,
            'company': self.company,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class JobPosting(Base):
    """Job posting model."""
    __tablename__ = 'job_postings'
    
    id = Column(Integer, primary_key=True)
    recruiter_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    title = Column(String(200), nullable=False)
    department = Column(String(100))
    location = Column(String(100))
    description = Column(Text, nullable=False)
    requirements = Column(Text)
    required_skills = Column(JSON)  # List of skills
    experience_level = Column(String(50))  # 'entry', 'mid', 'senior'
    status = Column(String(20), default='active')  # 'active', 'closed', 'draft'
    embedding = Column(JSON)  # Store SBERT embedding
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    recruiter = relationship('User', back_populates='job_postings')
    applications = relationship('Application', back_populates='job', cascade='all, delete-orphan')
    match_scores = relationship('MatchScore', back_populates='job', cascade='all, delete-orphan')
    
    def to_dict(self):
        """Convert to dictionary."""
        return {
            'id': self.id,
            'recruiter_id': self.recruiter_id,
            'title': self.title,
            'department': self.department,
            'location': self.location,
            'description': self.description,
            'requirements': self.requirements,
            'required_skills': self.required_skills,
            'experience_level': self.experience_level,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


class Resume(Base):
    """Resume model with parsed data."""
    __tablename__ = 'resumes'
    
    id = Column(Integer, primary_key=True)
    candidate_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_type = Column(String(10))  # 'pdf' or 'docx'
    
    # Parsed data
    raw_text = Column(Text)
    parsed_data = Column(JSON)  # Complete parsed JSON
    skills = Column(JSON)  # Extracted skills list
    experience_years = Column(Float)
    education = Column(JSON)  # Education history
    certifications = Column(JSON)
    projects = Column(JSON)
    
    # Embeddings
    embedding = Column(JSON)  # SBERT embedding
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    candidate = relationship('User', back_populates='resumes')
    applications = relationship('Application', back_populates='resume', cascade='all, delete-orphan')
    match_scores = relationship('MatchScore', back_populates='resume', cascade='all, delete-orphan')
    interviews = relationship('Interview', back_populates='resume', cascade='all, delete-orphan')
    
    def to_dict(self):
        """Convert to dictionary."""
        return {
            'id': self.id,
            'candidate_id': self.candidate_id,
            'filename': self.filename,
            'file_type': self.file_type,
            'parsed_data': self.parsed_data,
            'skills': self.skills,
            'experience_years': self.experience_years,
            'education': self.education,
            'certifications': self.certifications,
            'projects': self.projects,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Application(Base):
    """Application model linking candidates to jobs."""
    __tablename__ = 'applications'
    
    id = Column(Integer, primary_key=True)
    job_id = Column(Integer, ForeignKey('job_postings.id'), nullable=False)
    candidate_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    resume_id = Column(Integer, ForeignKey('resumes.id'), nullable=False)
    status = Column(String(50), default='applied')  # 'applied', 'screening', 'interview', 'rejected', 'accepted'
    match_score = Column(Float)
    notes = Column(Text)
    applied_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    job = relationship('JobPosting', back_populates='applications')
    candidate = relationship('User', back_populates='applications')
    resume = relationship('Resume', back_populates='applications')
    
    def to_dict(self):
        """Convert to dictionary."""
        return {
            'id': self.id,
            'job_id': self.job_id,
            'candidate_id': self.candidate_id,
            'resume_id': self.resume_id,
            'status': self.status,
            'match_score': self.match_score,
            'notes': self.notes,
            'applied_at': self.applied_at.isoformat() if self.applied_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


class MatchScore(Base):
    """Stores semantic similarity scores between resumes and jobs."""
    __tablename__ = 'match_scores'
    
    id = Column(Integer, primary_key=True)
    job_id = Column(Integer, ForeignKey('job_postings.id'), nullable=False)
    resume_id = Column(Integer, ForeignKey('resumes.id'), nullable=False)
    similarity_score = Column(Float, nullable=False)  # Cosine similarity [0, 1]
    skill_breakdown = Column(JSON)  # Detailed skill matching
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    job = relationship('JobPosting', back_populates='match_scores')
    resume = relationship('Resume', back_populates='match_scores')
    
    def to_dict(self):
        """Convert to dictionary."""
        return {
            'id': self.id,
            'job_id': self.job_id,
            'resume_id': self.resume_id,
            'similarity_score': self.similarity_score,
            'skill_breakdown': self.skill_breakdown,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Interview(Base):
    """Interview questions and preparation data."""
    __tablename__ = 'interviews'
    
    id = Column(Integer, primary_key=True)
    resume_id = Column(Integer, ForeignKey('resumes.id'), nullable=False)
    job_id = Column(Integer, ForeignKey('job_postings.id'))
    questions = Column(JSON)  # Generated interview questions
    difficulty = Column(String(20))  # 'beginner', 'intermediate', 'advanced'
    topics = Column(JSON)  # Topics covered
    feedback = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    resume = relationship('Resume', back_populates='interviews')
    
    def to_dict(self):
        """Convert to dictionary."""
        return {
            'id': self.id,
            'resume_id': self.resume_id,
            'job_id': self.job_id,
            'questions': self.questions,
            'difficulty': self.difficulty,
            'topics': self.topics,
            'feedback': self.feedback,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
