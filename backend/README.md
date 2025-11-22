# AI Hiring Framework - Backend

Backend API for the AI Hiring Framework with Resume Parsing, ATS Scoring, and Question Generation.

## Setup Instructions

### 1. Install Python Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Download spaCy Model

```bash
python -m spacy download en_core_web_sm
```

### 3. (Optional) Setup Gemini API Key

For GenAI question generation with Gemini:

1. Get API key from [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Set environment variable:
   ```bash
   # Windows
   set GEMINI_API_KEY=your_api_key_here
   
   # Linux/Mac
   export GEMINI_API_KEY=your_api_key_here
   ```

If Gemini API key is not set, the system will use template-based question generation.

### 4. Run the Server

```bash
python main.py
```

Or with uvicorn directly:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

## API Endpoints

### Health Check
```
GET /api/health
```

### Parse Resume
```
POST /api/resume/parse
Content-Type: multipart/form-data
Body: PDF file
```

### Calculate ATS Score
```
POST /api/ats/score
Content-Type: application/json
Body: {
  "resume_data": {
    "name": "...",
    "email": "...",
    "skills": [...],
    "experience": "..."
  },
  "job_description": {
    "title": "...",
    "description": "...",
    "required_skills": [...],
    "experience_years": 5
  }
}
```

### Generate Questions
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

## API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Modules

### 1. Resume Parser (`modules/resume_parser.py`)
- Extracts text from PDF resumes
- Uses spaCy and BERT for NER
- Extracts: name, email, phone, skills, experience, education

### 2. ATS Scorer (`modules/ats_scorer.py`)
- Uses Sentence-BERT for semantic similarity
- Calculates skill matching
- Generates ATS scores (0-100)
- Provides explanations

### 3. Question Generator (`modules/question_generator.py`)
- Generates MCQ questions using Gemini (if available)
- Falls back to template-based generation
- Role-specific and skill-based questions

## Notes

- First run will download ML models (may take time)
- Sentence-BERT model: ~90MB
- BERT NER model: ~400MB
- Ensure sufficient disk space and internet connection

