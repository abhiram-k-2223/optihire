# OptiHire - AI-Powered Recruitment Platform

![OptiHire](https://img.shields.io/badge/Status-Active-success)
![Flask](https://img.shields.io/badge/Backend-Flask-blue)
![React](https://img.shields.io/badge/Frontend-React-61dafb)
![AI](https://img.shields.io/badge/AI-BERT%20%7C%20Gemini-orange)

OptiHire is an intelligent recruitment platform that leverages Natural Language Processing, Semantic Matching, and Generative AI to revolutionize talent acquisition. Built with Flask and React, it automates resume screening, provides explainable AI-driven candidate rankings, and generates personalized interview questions.

## 🌟 Key Features

### For Recruiters
- **AI-Powered Resume Parsing**: Automatic extraction of skills, experience, and education using NER
- **Semantic Candidate Matching**: Sentence-BERT embeddings with cosine similarity scoring
- **Explainable AI**: Detailed skill breakdown showing why candidates match
- **Interview Question Generation**: LLM-powered questions tailored to candidate profiles
- **ATS Dashboard**: Track applications, view rankings, and manage jobs

### For Candidates
- **Resume Upload & Analysis**: Drag-and-drop PDF/DOCX with instant skill extraction
- **Job Recommendations**: Semantic matching to find best-fit opportunities
- **Interview Preparation**: AI-generated practice questions and feedback
- **Skill Gap Analysis**: Personalized recommendations for improvement

## 🏗️ Architecture

```
OptiHire/
├── Backend (Flask)
│   ├── models/           # NLP models (parser, matcher, generator)
│   ├── database/         # SQLAlchemy ORM models
│   ├── routes/           # RESTful API endpoints
│   └── utils/            # Helper functions
│
├── Frontend (React + Vite + Tailwind)
│   ├── src/pages/        # Page components
│   ├── src/components/   # Reusable UI components
│   └── src/utils/        # API client & auth context
│
└── AI Models
    ├── spaCy (NER)
    ├── Sentence-BERT (Embeddings)
    └── Gemini API (LLM)
```

## 🚀 Quick Start

### Prerequisites

- Python 3.10+ (or Python 3.14)
- Node.js 18+
- PostgreSQL (optional, SQLite works for dev)
- Gemini API Key (optional, for interview generation)

### Backend Setup

```bash
# 1. Navigate to project directory
cd /home/abhiram/projects/tags

# 2. Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# 3. Install Python dependencies
pip install -r requirements.txt

# 4. Download spaCy model
python -m spacy download en_core_web_sm

# 5. Configure environment variables
cp .env.example .env
# Edit .env and add your Gemini API key (optional)

# 6. Initialize database
python app.py
# This will create tables on first run

# 7. Run Flask server
python app.py
```

The backend will be available at `http://localhost:5000`

### Frontend Setup

```bash
# 1. Navigate to frontend directory
cd frontend

# 2. Install dependencies
npm install

# 3. Run development server
npm run dev
```

The frontend will be available at `http://localhost:5173`

## 🔧 Configuration

### Environment Variables (.env)

```env
# Flask
SECRET_KEY=your-secret-key
JWT_SECRET_KEY=your-jwt-secret

# Database (choose one)
DATABASE_URL=sqlite:///optihire.db  # For development
# DATABASE_URL=postgresql://user:pass@localhost:5432/optihire  # For production

# Gemini API (optional, for interview generation)
GEMINI_API_KEY=your-gemini-api-key

# File Upload
UPLOAD_FOLDER=uploads
MAX_FILE_SIZE=16777216  # 16MB
```

## 📡 API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login and get JWT token
- `GET /api/auth/profile` - Get current user profile

### Jobs
- `GET /api/jobs` - List all jobs
- `POST /api/jobs` - Create job (recruiter only)
- `GET /api/jobs/<id>` - Get job details
- `PUT /api/jobs/<id>` - Update job
- `DELETE /api/jobs/<id>` - Delete job

### Resumes
- `POST /api/resumes/upload` - Upload & parse resume
- `GET /api/resumes/<id>` - Get resume details
- `GET /api/resumes/<id>/analysis` - Get skill analysis
- `GET /api/resumes/my-resumes` - Get user's resumes

### Matching
- `POST /api/match` - Match resume to job
- `GET /api/match/jobs/<id>/candidates` - Get ranked candidates
- `GET /api/match/candidates/<id>/score-breakdown` - Get score explanation
- `POST /api/match/bulk-match` - Match multiple resumes

### Interview
- `POST /api/interview/generate` - Generate interview questions
- `GET /api/interview/<id>` - Get interview questions
- `POST /api/interview/<id>/feedback` - Submit feedback

## 🧠 AI/ML Components

### 1. Resume Parser (`models/resume_parser.py`)
- Extracts text from PDF and DOCX files
- Uses spaCy NER for entity recognition
- Identifies skills, experience, education, certifications
- Outputs structured JSON

### 2. Semantic Matcher (`models/semantic_matcher.py`)
- Loads Sentence-BERT model (all-MiniLM-L6-v2)
- Generates 384-dimensional embeddings
- Calculates cosine similarity between resume and job
- Provides skill breakdown and recommendations

### 3. Interview Generator (`models/interview_generator.py`)
- Uses Gemini API for question generation
- Adjusts difficulty based on experience level
- Provides sample answers and evaluation criteria
- Falls back to template questions if API unavailable

## 🎨 Frontend Features

### Design System
- **Tailwind CSS** with custom color palette
- **Gradient backgrounds** and glassmorphism effects
- **Smooth animations** (fade-in, slide-up, pulse)
- **Responsive grid layouts** for all screen sizes
- **Dark mode support** (configurable)

### Components
- Drag-and-drop file upload
- Real-time search and filtering
- Interactive charts for score visualization
- Reusable button, card, and badge components
- Protected routes with authentication

## 📊 Database Schema

```sql
Users (id, email, password_hash, full_name, role, company)
JobPostings (id, recruiter_id, title, description, required_skills, embedding)
Resumes (id, candidate_id, filename, parsed_data, skills, embedding)
Applications (id, job_id, candidate_id, resume_id, status, match_score)
MatchScores (id, job_id, resume_id, similarity_score, skill_breakdown)
Interviews (id, resume_id, job_id, questions, difficulty, feedback)
```

## 🧪 Testing

### Backend Tests
```bash
# Install test dependencies
pip install pytest pytest-flask

# Run tests
pytest tests/ -v

# Test specific modules
pytest tests/test_resume_parser.py -v
pytest tests/test_semantic_matcher.py -v
```

### Frontend Tests
```bash
cd frontend
npm test
```

## 🔒 Security Features

- **JWT Authentication** with token expiration
- **Password hashing** using bcrypt
- **File validation** (type and size limits)
- **CORS configuration** for secure API access
- **SQL injection prevention** via SQLAlchemy ORM
- **Environment-based secrets** (no hardcoded keys)

## 📈 Performance

- **Resume parsing**: ~3-5 seconds per document
- **Semantic matching**: ~200ms per candidate
- **Bulk matching**: ~30 seconds for 100 candidates
- **API response time**: <200ms for simple queries

## 🎯 Use Cases

1. **Startup Recruiting**: Quickly screen hundreds of applications
2. **Technical Hiring**: Match candidates based on specific tech stacks
3. **Career Development**: Help candidates identify skill gaps
4. **Interview Prep**: Generate practice questions for job seekers

## 🛠️ Tech Stack

### Backend
```
Flask          - Web framework
SQLAlchemy     - ORM
PostgreSQL     - Database
spaCy          - NER & NLP
Sentence-BERT  - Semantic embeddings
Gemini API     - LLM for interview generation
JWT            - Authentication
```

### Frontend
```
React 18       - UI library
Vite           - Build tool
Tailwind CSS   - Styling
Axios          - HTTP client
React Router   - Navigation
Lucide React   - Icons
Chart.js       - Visualizations
```

## 📝 Project Structure

```
optihire/
├── app.py                      # Flask application entry
├── config.py                   # Configuration management
├── requirements.txt            # Python dependencies
│
├── database/
│   ├── __init__.py
│   ├── models.py               # SQLAlchemy models
│   └── db.py                   # Database connection
│
├── models/
│   ├── __init__.py
│   ├── resume_parser.py        # NER-based parser
│   ├── semantic_matcher.py     # SBERT matching
│   └── interview_generator.py  # LLM question generation
│
├── routes/
│   ├── __init__.py
│   ├── auth.py                 # Authentication endpoints
│   ├── jobs.py                 # Job management
│   ├── resumes.py              # Resume upload/processing
│   ├── matching.py             # Candidate matching
│   └── interview.py            # Interview generation
│
├── frontend/
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   ├── index.html
│   │
│   └── src/
│       ├── main.jsx
│       ├── App.jsx             # Main app with routing
│       ├── index.css           # Global styles
│       │
│       ├── pages/
│       │   ├── Home.jsx
│       │   ├── Login.jsx
│       │   ├── Register.jsx
│       │   ├── RecruiterDashboard.jsx
│       │   └── CandidatePortal.jsx
│       │
│       └── utils/
│           ├── api.js          # Axios API client
│           └── AuthContext.jsx # Authentication context
│
└── uploads/                    # Resume storage directory
```

## 🤝 Contributing

This is an academic project based on the IEEE paper "OptiHire: An AI Powered Platform for Optimizing Talent Acquisition and Simplifying Recruitment".

## 📄 License

Educational/Research Project

## 👥 Team

- P. Purushotham
- Nimmagadda Narendra
- Penikelapati Tej Pavan
- Chenoori Abhinay
- Malige Nethranand

**Institution**: MLR Institute of Technology, Hyderabad

## 🎓 Academic Reference

This implementation is based on the research paper:
"OptiHire: An AI Powered Platform for Optimizing Talent Acquisition and Simplifying Recruitment"

## 🆘 Troubleshooting

### spaCy Model Not Found
```bash
python -m spacy download en_core_web_sm
```

### Database Connection Error
```bash
# Using SQLite (no setup needed)
DATABASE_URL=sqlite:///optihire.db

# Or install PostgreSQL and create database
createdb optihire
```

### Frontend Build Errors
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### API CORS Issues
Check that CORS_ORIGINS in config.py includes your frontend URL

## 📞 Support

For issues or questions about the implementation, please refer to the code comments and documentation.

---

**Made with ❤️ and AI** - OptiHire revolutionizes recruitment through intelligent automation
