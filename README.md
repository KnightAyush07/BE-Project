# AI Framework for Automated and Explainable Hiring

An intelligent hiring system that automates the technical hiring process using Machine Learning, Generative AI, and Explainable AI (XAI).

## 🎯 Features

### Stage-1 (Current Implementation)
- ✅ **Resume Parsing Module**: Extracts skills, experience, and education using spaCy and BERT
- ✅ **ATS Scoring Module**: Generates ATS scores using Sentence-BERT and cosine similarity
- ✅ **GenAI Question Generation**: Creates role-specific MCQs using Gemini or template-based generation
- ✅ **Modern Frontend**: React + TypeScript + Tailwind CSS with shadcn/ui components
- ✅ **RESTful API**: FastAPI backend with comprehensive endpoints

### Future Stages (Planned)
- 🔄 AI Interview Module with GenAI reasoning
- 🔄 Explainability Module (XAI) using SHAP and LIME
- 🔄 Fairness Module with Fairlearn for bias detection
- 🔄 Online Assessment with AI proctoring
- 🔄 Full HR Dashboard with analytics

## 🚀 Quick Start

### Prerequisites
- Node.js 18+ and npm
- Python 3.9+
- pip (Python package manager)

### Frontend Setup

```bash
# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend will run on `http://localhost:5173` (or port 8080 as configured)

### Backend Setup

```bash
# Navigate to backend directory
cd backend

# Install Python dependencies
pip install -r requirements.txt

# Download spaCy model
python -m spacy download en_core_web_sm

# (Optional) Set Gemini API key for GenAI question generation
# Windows:
set GEMINI_API_KEY=your_api_key_here

# Linux/Mac:
export GEMINI_API_KEY=your_api_key_here

# Run the backend server
python main.py
```

Backend API will run on `http://localhost:8000`

### Environment Variables

Create a `.env` file in the root directory:

```env
VITE_API_URL=http://localhost:8000
GEMINI_API_KEY=your_gemini_api_key_here  # Optional
```

## 📁 Project Structure

```
PROJECT/
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── modules/
│   │   ├── resume_parser.py    # Resume parsing with spaCy & BERT
│   │   ├── ats_scorer.py       # ATS scoring with Sentence-BERT
│   │   └── question_generator.py  # GenAI question generation
│   ├── requirements.txt        # Python dependencies
│   └── README.md              # Backend documentation
├── src/
│   ├── pages/                  # React pages
│   │   ├── Index.tsx          # Resume upload & parsing
│   │   ├── ATSResults.tsx     # ATS scoring results
│   │   ├── QuestionGenerator.tsx  # Question generation
│   │   └── HRDashboard.tsx    # HR analytics dashboard
│   ├── components/            # React components
│   ├── lib/
│   │   └── api.ts             # API client functions
│   └── ...
└── README.md
```

## 🔌 API Endpoints

### Resume Parsing
```
POST /api/resume/parse
Content-Type: multipart/form-data
Body: PDF file
```

### ATS Scoring
```
POST /api/ats/score
Content-Type: application/json
Body: {
  "resume_data": {...},
  "job_description": {...}
}
```

### Question Generation
```
POST /api/questions/generate
Content-Type: application/json
Body: {
  "role": "Software Engineer",
  "skills": ["Python", "React"],
  "experience": "5 years",
  "num_questions": 5
}
```

### Health Check
```
GET /api/health
```

## 📚 Documentation

- **Backend API Docs**: Visit `http://localhost:8000/docs` (Swagger UI) or `http://localhost:8000/redoc` (ReDoc)
- **Backend README**: See `backend/README.md` for detailed backend setup

## 🛠️ Technologies Used

### Frontend
- React 18
- TypeScript
- Vite
- Tailwind CSS
- shadcn/ui
- React Router
- TanStack Query

### Backend
- FastAPI
- spaCy (NLP)
- Sentence-BERT (Semantic Similarity)
- Transformers (BERT NER)
- PyPDF2 (PDF Processing)
- Google Generative AI (Gemini) - Optional

## 🎨 Features Overview

1. **Candidate Registration**: Upload resume in PDF format
2. **Resume Parsing**: Automatic extraction of skills, experience, education
3. **ATS Matching**: Score resumes against job descriptions
4. **Question Generation**: AI-powered MCQ generation for assessments
5. **HR Dashboard**: Analytics and insights for hiring decisions

## 📝 Notes

- First run will download ML models (may take time)
- Sentence-BERT model: ~90MB
- BERT NER model: ~400MB
- Ensure sufficient disk space and internet connection
- Gemini API key is optional - system falls back to template-based generation

## 🤝 Contributing

This is a Stage-1 implementation. Future stages will add:
- AI Interview scoring
- XAI reports with SHAP/LIME
- Fairness metrics with Fairlearn
- Online assessment with proctoring
- Enhanced HR dashboard

## 📄 License

Developed by Ayush Gawande

---

For detailed backend setup instructions, see [backend/README.md](backend/README.md)
