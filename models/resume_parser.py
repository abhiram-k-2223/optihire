import os
import re
import spacy
from docx import Document
import PyPDF2
import pdfplumber
from typing import Dict, List, Optional

class ResumeParser:
    """Resume parser using NER and text processing."""
    
    def __init__(self, spacy_model='en_core_web_sm'):
        """Initialize parser with spaCy model."""
        try:
            self.nlp = spacy.load(spacy_model)
        except OSError:
            print(f"Downloading spaCy model: {spacy_model}")
            os.system(f"python -m spacy download {spacy_model}")
            self.nlp = spacy.load(spacy_model)
        
        # Common skill keywords (can be expanded)
        self.tech_skills = {
            'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'ruby', 'go', 'rust',
            'react', 'angular', 'vue', 'node.js', 'express', 'django', 'flask', 'spring',
            'sql', 'postgresql', 'mysql', 'mongodb', 'redis', 'elasticsearch',
            'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins', 'git',
            'machine learning', 'deep learning', 'nlp', 'computer vision', 'ai',
            'tensorflow', 'pytorch', 'scikit-learn', 'pandas', 'numpy',
            'html', 'css', 'tailwind', 'bootstrap', 'sass',
            'rest api', 'graphql', 'microservices', 'agile', 'scrum',
            'linux', 'bash', 'shell scripting', 'data structures', 'algorithms'
        }
        
        self.soft_skills = {
            'leadership', 'communication', 'teamwork', 'problem solving',
            'critical thinking', 'time management', 'adaptability', 'creativity'
        }
    
    def extract_text_from_pdf(self, file_path: str) -> str:
        """Extract text from PDF file."""
        text = ""
        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            print(f"pdfplumber failed: {e}, trying PyPDF2")
            try:
                with open(file_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    for page in pdf_reader.pages:
                        text += page.extract_text() + "\n"
            except Exception as e2:
                print(f"PyPDF2 also failed: {e2}")
                raise Exception(f"Failed to extract PDF text: {e2}")
        
        return text.strip()
    
    def extract_text_from_docx(self, file_path: str) -> str:
        """Extract text from DOCX file."""
        try:
            doc = Document(file_path)
            text = "\n".join([para.text for para in doc.paragraphs])
            return text.strip()
        except Exception as e:
            raise Exception(f"Failed to extract DOCX text: {e}")
    
    def extract_text(self, file_path: str, file_type: str) -> str:
        """Extract text based on file type."""
        if file_type.lower() == 'pdf':
            return self.extract_text_from_pdf(file_path)
        elif file_type.lower() in ['docx', 'doc']:
            return self.extract_text_from_docx(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_type}")
    
    def extract_email(self, text: str) -> Optional[str]:
        """Extract email address from text."""
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        matches = re.findall(email_pattern, text)
        return matches[0] if matches else None
    
    def extract_phone(self, text: str) -> Optional[str]:
        """Extract phone number from text."""
        phone_pattern = r'(\+?\d{1,3}[-.\s]?)?(\(?\d{3}\)?[-.\s]?)?\d{3}[-.\s]?\d{4}'
        matches = re.findall(phone_pattern, text)
        if matches:
            return ''.join(matches[0])
        return None
    
    def extract_skills(self, text: str) -> Dict[str, List[str]]:
        """Extract technical and soft skills."""
        text_lower = text.lower()
        
        tech_skills_found = []
        for skill in self.tech_skills:
            # Use word boundaries to avoid partial matches
            pattern = r'\b' + re.escape(skill) + r'\b'
            if re.search(pattern, text_lower):
                tech_skills_found.append(skill)
        
        soft_skills_found = []
        for skill in self.soft_skills:
            pattern = r'\b' + re.escape(skill) + r'\b'
            if re.search(pattern, text_lower):
                soft_skills_found.append(skill)
        
        # Use NER to find additional entities that might be skills
        doc = self.nlp(text)
        for ent in doc.ents:
            if ent.label_ in ['PRODUCT', 'ORG'] and len(ent.text.split()) <= 3:
                skill_lower = ent.text.lower()
                if skill_lower not in tech_skills_found and skill_lower not in soft_skills_found:
                    tech_skills_found.append(ent.text)
        
        return {
            'technical': list(set(tech_skills_found)),
            'soft': list(set(soft_skills_found))
        }
    
    def extract_experience_years(self, text: str) -> Optional[float]:
        """Extract years of experience."""
        # Look for patterns like "5 years", "3+ years", "2-4 years"
        patterns = [
            r'(\d+)\+?\s*years?\s+(?:of\s+)?experience',
            r'experience[:\s]+(\d+)\+?\s*years?',
            r'(\d+)-\d+\s*years?\s+(?:of\s+)?experience'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text.lower())
            if matches:
                return float(matches[0])
        
        return None
    
    def extract_education(self, text: str) -> List[Dict[str, str]]:
        """Extract education information."""
        education = []
        
        # Common degree patterns
        degree_patterns = [
            r'(?:bachelor|b\.?s\.?|b\.?a\.?|b\.?tech|b\.?e\.?)(?:\s+(?:of|in))?\s+([a-z\s]+)',
            r'(?:master|m\.?s\.?|m\.?a\.?|m\.?tech|m\.?e\.?)(?:\s+(?:of|in))?\s+([a-z\s]+)',
            r'(?:phd|ph\.?d\.?|doctorate)(?:\s+(?:of|in))?\s+([a-z\s]+)'
        ]
        
        text_lower = text.lower()
        for pattern in degree_patterns:
            matches = re.finditer(pattern, text_lower)
            for match in matches:
                degree_type = match.group(0).split()[0].upper()
                field = match.group(1).strip() if len(match.groups()) > 0 else "Unknown"
                education.append({
                    'degree': degree_type,
                    'field': field.title()
                })
        
        # Use NER to find universities
        doc = self.nlp(text)
        institutions = [ent.text for ent in doc.ents if ent.label_ == 'ORG']
        
        # Match institutions to degrees if possible
        for i, edu in enumerate(education):
            if i < len(institutions):
                edu['institution'] = institutions[i]
        
        return education if education else [{'degree': 'Not specified'}]
    
    def extract_certifications(self, text: str) -> List[str]:
        """Extract certifications."""
        certifications = []
        
        # Common certification patterns
        cert_keywords = ['certified', 'certification', 'certificate']
        
        lines = text.split('\n')
        for line in lines:
            line_lower = line.lower()
            if any(keyword in line_lower for keyword in cert_keywords):
                certifications.append(line.strip())
        
        return certifications[:5]  # Limit to top 5
    
    def parse(self, file_path: str, file_type: str) -> Dict:
        """Main parsing method."""
        # Extract raw text
        raw_text = self.extract_text(file_path, file_type)
        
        # Extract all components
        parsed_data = {
            'raw_text': raw_text,
            'email': self.extract_email(raw_text),
            'phone': self.extract_phone(raw_text),
            'skills': self.extract_skills(raw_text),
            'experience_years': self.extract_experience_years(raw_text),
            'education': self.extract_education(raw_text),
            'certifications': self.extract_certifications(raw_text),
        }
        
        return parsed_data


# Singleton instance
_parser_instance = None

def get_parser():
    """Get singleton parser instance."""
    global _parser_instance
    if _parser_instance is None:
        _parser_instance = ResumeParser()
    return _parser_instance
