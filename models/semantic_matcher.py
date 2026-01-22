import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from typing import List, Dict, Tuple
import torch

class SemanticMatcher:
    """Semantic similarity matcher using Sentence-BERT."""
    
    def __init__(self, model_name='sentence-transformers/all-MiniLM-L6-v2'):
        """Initialize with Sentence-BERT model."""
        print(f"Loading Sentence-BERT model: {model_name}")
        
        # Use GPU if available
        device = 'cuda' if torch.cuda.is_available() else 'cpu'
        print(f"Using device: {device}")
        
        self.model = SentenceTransformer(model_name, device=device)
        print("✓ Sentence-BERT model loaded successfully")
    
    def generate_embedding(self, text: str) -> np.ndarray:
        """Generate embedding for text."""
        if not text or not text.strip():
            # Return zero vector for empty text
            return np.zeros(384)  # all-MiniLM-L6-v2 produces 384-dim vectors
        
        embedding = self.model.encode(text, convert_to_numpy=True)
        return embedding
    
    def prepare_resume_text(self, parsed_resume: Dict) -> str:
        """Prepare resume text for embedding."""
        parts = []
        
        # Add skills
        if parsed_resume.get('skills'):
            skills = parsed_resume['skills']
            if skills.get('technical'):
                parts.append(f"Technical Skills: {', '.join(skills['technical'])}")
            if skills.get('soft'):
                parts.append(f"Soft Skills: {', '.join(skills['soft'])}")
        
        # Add experience
        if parsed_resume.get('experience_years'):
            parts.append(f"Experience: {parsed_resume['experience_years']} years")
        
        # Add education
        if parsed_resume.get('education'):
            for edu in parsed_resume['education']:
                degree = edu.get('degree', '')
                field = edu.get('field', '')
                if degree or field:
                    parts.append(f"Education: {degree} in {field}")
        
        # Add certifications
        if parsed_resume.get('certifications'):
            parts.append(f"Certifications: {', '.join(parsed_resume['certifications'][:3])}")
        
        # Add raw text snippet for context
        if parsed_resume.get('raw_text'):
            # Take first 500 characters for additional context
            raw_snippet = parsed_resume['raw_text'][:500]
            parts.append(raw_snippet)
        
        return " | ".join(parts)
    
    def prepare_job_text(self, job_posting: Dict) -> str:
        """Prepare job posting text for embedding."""
        parts = []
        
        # Add title
        if job_posting.get('title'):
            parts.append(f"Title: {job_posting['title']}")
        
        # Add required skills
        if job_posting.get('required_skills'):
            skills = job_posting['required_skills']
            if isinstance(skills, list):
                parts.append(f"Required Skills: {', '.join(skills)}")
            elif isinstance(skills, str):
                parts.append(f"Required Skills: {skills}")
        
        # Add experience level
        if job_posting.get('experience_level'):
            parts.append(f"Experience Level: {job_posting['experience_level']}")
        
        # Add description
        if job_posting.get('description'):
            parts.append(job_posting['description'])
        
        # Add requirements
        if job_posting.get('requirements'):
            parts.append(f"Requirements: {job_posting['requirements']}")
        
        return " | ".join(parts)
    
    def calculate_similarity(self, resume_embedding: np.ndarray, 
                           job_embedding: np.ndarray) -> float:
        """Calculate cosine similarity between two embeddings."""
        if resume_embedding.ndim == 1:
            resume_embedding = resume_embedding.reshape(1, -1)
        if job_embedding.ndim == 1:
            job_embedding = job_embedding.reshape(1, -1)
        
        similarity = cosine_similarity(resume_embedding, job_embedding)[0][0]
        return float(similarity)
    
    def match_resume_to_job(self, resume_data: Dict, job_data: Dict) -> Dict:
        """Match a single resume to a job posting."""
        # Prepare texts
        resume_text = self.prepare_resume_text(resume_data)
        job_text = self.prepare_job_text(job_data)
        
        # Generate embeddings
        resume_embedding = self.generate_embedding(resume_text)
        job_embedding = self.generate_embedding(job_text)
        
        # Calculate similarity
        similarity_score = self.calculate_similarity(resume_embedding, job_embedding)
        
        # Calculate skill breakdown
        skill_breakdown = self._calculate_skill_breakdown(resume_data, job_data)
        
        return {
            'similarity_score': similarity_score,
            'resume_embedding': resume_embedding.tolist(),
            'job_embedding': job_embedding.tolist(),
            'skill_breakdown': skill_breakdown
        }
    
    def _calculate_skill_breakdown(self, resume_data: Dict, job_data: Dict) -> Dict:
        """Calculate detailed skill matching breakdown."""
        breakdown = {
            'matched_skills': [],
            'missing_skills': [],
            'additional_skills': [],
            'skill_match_percentage': 0.0
        }
        
        # Get resume skills
        resume_skills = set()
        if resume_data.get('skills'):
            if resume_data['skills'].get('technical'):
                resume_skills.update([s.lower() for s in resume_data['skills']['technical']])
        
        # Get job required skills
        job_skills = set()
        if job_data.get('required_skills'):
            if isinstance(job_data['required_skills'], list):
                job_skills.update([s.lower() for s in job_data['required_skills']])
            elif isinstance(job_data['required_skills'], str):
                job_skills.update([s.strip().lower() for s in job_data['required_skills'].split(',')])
        
        if not job_skills:
            return breakdown
        
        # Calculate matches
        matched = resume_skills.intersection(job_skills)
        missing = job_skills - resume_skills
        additional = resume_skills - job_skills
        
        breakdown['matched_skills'] = list(matched)
        breakdown['missing_skills'] = list(missing)
        breakdown['additional_skills'] = list(additional)
        breakdown['skill_match_percentage'] = (len(matched) / len(job_skills)) * 100 if job_skills else 0
        
        return breakdown
    
    def rank_candidates(self, resumes: List[Dict], job_data: Dict, 
                       top_n: int = 10) -> List[Tuple[Dict, float, Dict]]:
        """Rank multiple candidates for a job."""
        results = []
        
        for resume in resumes:
            match_result = self.match_resume_to_job(resume, job_data)
            results.append((
                resume,
                match_result['similarity_score'],
                match_result['skill_breakdown']
            ))
        
        # Sort by similarity score (descending)
        results.sort(key=lambda x: x[1], reverse=True)
        
        # Return top N
        return results[:top_n]


# Singleton instance
_matcher_instance = None

def get_matcher():
    """Get singleton matcher instance."""
    global _matcher_instance
    if _matcher_instance is None:
        _matcher_instance = SemanticMatcher()
    return _matcher_instance
