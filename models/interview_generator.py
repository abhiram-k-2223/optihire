import os
import google.generativeai as genai
from typing import Dict, List, Optional
from config import Config

class InterviewGenerator:
    """Generate interview questions using Gemini LLM."""
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize with Gemini API key."""
        self.api_key = api_key or Config.GEMINI_API_KEY
        
        if not self.api_key:
            print("⚠ Warning: Gemini API key not set. Interview generation will not work.")
            self.model = None
            return
        
        try:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-pro')
            print("✓ Gemini API initialized successfully")
        except Exception as e:
            print(f"⚠ Error initializing Gemini: {e}")
            self.model = None
    
    def _determine_difficulty(self, experience_years: Optional[float]) -> str:
        """Determine question difficulty based on experience."""
        if not experience_years:
            return 'beginner'
        elif experience_years < 2:
            return 'beginner'
        elif experience_years < 5:
            return 'intermediate'
        else:
            return 'advanced'
    
    def generate_questions(self, resume_data: Dict, job_data: Optional[Dict] = None, 
                          num_questions: int = 5) -> Dict:
        """Generate interview questions based on resume and job."""
        if not self.model:
            return self._get_fallback_questions(resume_data)
        
        # Determine difficulty
        difficulty = self._determine_difficulty(resume_data.get('experience_years'))
        
        # Extract skills
        skills = []
        if resume_data.get('skills'):
            if resume_data['skills'].get('technical'):
                skills.extend(resume_data['skills']['technical'][:5])  # Top 5 skills
        
        # Build prompt
        prompt = self._build_prompt(resume_data, job_data, skills, difficulty, num_questions)
        
        try:
            # Generate questions
            response = self.model.generate_content(prompt)
            questions_text = response.text
            
            # Parse questions
            questions = self._parse_questions(questions_text)
            
            return {
                'questions': questions,
                'difficulty': difficulty,
                'topics': skills,
                'num_questions': len(questions)
            }
        
        except Exception as e:
            print(f"Error generating questions: {e}")
            return self._get_fallback_questions(resume_data)
    
    def _build_prompt(self, resume_data: Dict, job_data: Optional[Dict], 
                     skills: List[str], difficulty: str, num_questions: int) -> str:
        """Build prompt for LLM."""
        job_title = job_data.get('title', 'Software Engineer') if job_data else 'Software Engineer'
        skills_str = ', '.join(skills) if skills else 'general programming'
        
        prompt = f"""You are an expert technical interviewer preparing interview questions.

**Candidate Profile:**
- Experience Level: {difficulty.title()}
- Technical Skills: {skills_str}
- Experience: {resume_data.get('experience_years', 'Not specified')} years

**Job Role:** {job_title}

**Task:** Generate {num_questions} high-quality technical interview questions suitable for this candidate.

**Requirements:**
1. Questions should match the {difficulty} difficulty level
2. Focus on the candidate's skills: {skills_str}
3. Include a mix of:
   - Conceptual understanding questions
   - Problem-solving scenarios
   - Real-world application questions
4. For each question, provide:
   - The question itself
   - Key points to look for in the answer
   - Difficulty rating (Easy/Medium/Hard)

**Format:** Return ONLY the questions in this exact format:

Q1: [Question text]
Key Points: [What to look for]
Difficulty: [Easy/Medium/Hard]

Q2: [Question text]
Key Points: [What to look for]
Difficulty: [Easy/Medium/Hard]

... and so on.

Generate the questions now:"""
        
        return prompt
    
    def _parse_questions(self, questions_text: str) -> List[Dict]:
        """Parse generated questions into structured format."""
        questions = []
        lines = questions_text.strip().split('\n')
        
        current_question = {}
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            if line.startswith('Q') and ':' in line:
                if current_question:
                    questions.append(current_question)
                current_question = {'question': line.split(':', 1)[1].strip()}
            elif line.startswith('Key Points:'):
                current_question['key_points'] = line.split(':', 1)[1].strip()
            elif line.startswith('Difficulty:'):
                current_question['difficulty'] = line.split(':', 1)[1].strip()
        
        # Add last question
        if current_question:
            questions.append(current_question)
        
        # If parsing failed, try simpler approach
        if not questions:
            questions = self._simple_parse(questions_text)
        
        return questions
    
    def _simple_parse(self, text: str) -> List[Dict]:
        """Simple parsing fallback."""
        questions = []
        for i, line in enumerate(text.split('\n'), 1):
            line = line.strip()
            if line and not line.startswith(('Key Points', 'Difficulty', '**', '#')):
                # Remove question numbering
                clean_line = line.lstrip('0123456789.Q) ')
                if clean_line:
                    questions.append({
                        'question': clean_line,
                        'key_points': 'Evaluate based on technical accuracy and depth',
                        'difficulty': 'Medium'
                    })
        
        return questions[:5]  # Limit to 5
    
    def _get_fallback_questions(self, resume_data: Dict) -> Dict:
        """Get fallback questions when API is not available."""
        skills = []
        if resume_data.get('skills') and resume_data['skills'].get('technical'):
            skills = resume_data['skills']['technical'][:3]
        
        difficulty = self._determine_difficulty(resume_data.get('experience_years'))
        
        # Generic questions
        questions = [
            {
                'question': f"Can you explain your experience with {skills[0] if skills else 'your primary technology'}?",
                'key_points': 'Look for practical examples, depth of knowledge, and real-world applications',
                'difficulty': 'Medium'
            },
            {
                'question': "Describe a challenging technical problem you've solved recently.",
                'key_points': 'Problem-solving approach, technical depth, communication skills',
                'difficulty': 'Medium'
            },
            {
                'question': "How do you stay updated with new technologies and best practices?",
                'key_points': 'Learning mindset, resources used, continuous improvement',
                'difficulty': 'Easy'
            },
            {
                'question': "Explain a situation where you had to optimize code or system performance.",
                'key_points': 'Performance awareness, measurement, optimization techniques',
                'difficulty': 'Hard'
            },
            {
                'question': "How do you approach debugging a complex issue in production?",
                'key_points': 'Systematic approach, tools knowledge, debugging methodology',
                'difficulty': 'Medium'
            }
        ]
        
        return {
            'questions': questions,
            'difficulty': difficulty,
            'topics': skills or ['general programming'],
            'num_questions': len(questions),
            'note': 'Fallback questions (API not configured)'
        }
    
    def generate_feedback(self, resume_data: Dict, job_data: Dict, 
                         match_score: float, skill_breakdown: Dict) -> str:
        """Generate personalized feedback for candidate."""
        if not self.model:
            return self._get_fallback_feedback(skill_breakdown)
        
        prompt = f"""You are a career coach providing constructive feedback to a job applicant.

**Match Score:** {match_score:.2%}

**Matched Skills:** {', '.join(skill_breakdown.get('matched_skills', []))}
**Missing Skills:** {', '.join(skill_breakdown.get('missing_skills', []))}
**Additional Skills:** {', '.join(skill_breakdown.get('additional_skills', []))}

**Task:** Provide encouraging, actionable feedback (max 150 words) that:
1. Acknowledges their strengths
2. Identifies skill gaps to work on
3. Suggests specific resources or actions to improve
4. Maintains a positive, professional tone

Write the feedback now:"""
        
        try:
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            print(f"Error generating feedback: {e}")
            return self._get_fallback_feedback(skill_breakdown)
    
    def _get_fallback_feedback(self, skill_breakdown: Dict) -> str:
        """Fallback feedback when API is not available."""
        matched = skill_breakdown.get('matched_skills', [])
        missing = skill_breakdown.get('missing_skills', [])
        
        feedback = f"Thank you for your application. "
        
        if matched:
            feedback += f"Your skills in {', '.join(matched[:3])} align well with our requirements. "
        
        if missing:
            feedback += f"To strengthen your profile, consider developing expertise in: {', '.join(missing[:3])}. "
        
        feedback += "We encourage you to continue building your skills and apply again in the future."
        
        return feedback


# Singleton instance
_generator_instance = None

def get_generator():
    """Get singleton generator instance."""
    global _generator_instance
    if _generator_instance is None:
        _generator_instance = InterviewGenerator()
    return _generator_instance
