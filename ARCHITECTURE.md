# AI Hiring Framework - Architecture Documentation

## System Architecture

```mermaid
flowchart TB

  %% Candidate / Public side (Top)
  subgraph CAND["👤 Candidate Portal (Frontend)"]
    CF["React + TypeScript (Lovable UI)"]
    CF2["Resume Upload • Role Selection"]
  end

  %% API / Orchestration
  subgraph API["🔁 Backend & Orchestration (FastAPI)"]
    API_CORE["FastAPI + LangChain orchestrator"]
  end

  %% ML Layer (Stage 1-2)
  subgraph ML["🤖 ML Layer (Stage 1 & 2)"]
    P["Resume Parsing (spaCy, BERT)"]
    M["Resume–JD Matching (Sentence-BERT, MiniLM, Cosine + LR)"]
  end

  %% GenAI Layer (Stage 3-4)
  subgraph GEN["💡 GenAI Layer (Stage 3 & 4)"]
    QG["Question Generation (Gemini / LLaMA)"]
    IV["AI Interview Evaluation (Gemini / LLaMA)"]
  end

  %% Explainability & Fairness (Stage 5-6)
  subgraph XAI["🔍 Explainability & Fairness"]
    EX["Explainability (SHAP, LIME)"]
    FF["Fairness Check (Fairlearn)"]
  end

  %% Storage & Retrieval
  subgraph DB["🗄️ Storage"]
    SQL["PostgreSQL (structured data)"]
    VDB["ChromaDB / FAISS (embeddings)"]
    LOGS["Logs & Audit (S3 / Files)"]
  end

  %% HR Dashboard (Bottom)
  subgraph HR["🧑‍💼 HR Dashboard & Admin"]
    HRUI["React (Lovable) / Streamlit dashboards"]
    NOTIF["Notifications • Shortlist Control"]
  end

  %% Flows
  CF2 -->|upload + role| API_CORE
  API_CORE --> P
  P --> SQL
  P --> VDB
  P --> M
  M --> SQL
  M --> VDB
  API_CORE --> QG
  QG --> SQL
  QG --> API_CORE
  API_CORE --> IV
  IV --> SQL
  IV --> API_CORE
  M -->|ATS scores → HR| HRUI
  SQL --> HRUI
  VDB --> HRUI
  EX --> HRUI
  FF --> HRUI
  M --> EX
  IV --> EX
  M --> FF
  IV --> FF
  HRUI -->|HR selects shortlist| API_CORE
  API_CORE --> NOTIF

  style CAND fill:#e6f7ff,stroke:#007acc,stroke-width:1.5px
  style API fill:#f0f5ff,stroke:#5b5fc7,stroke-width:1.5px
  style ML fill:#fff1e6,stroke:#d46a00,stroke-width:1.2px
  style GEN fill:#f3e8ff,stroke:#6a2fb0,stroke-width:1.2px
  style XAI fill:#fffbe6,stroke:#b68f00,stroke-width:1.2px
  style DB fill:#e9fff0,stroke:#0a7a3f,stroke-width:1.2px
  style HR fill:#f0f8ff,stroke:#0b5fa5,stroke-width:1.5px
```

## Implementation Status

### ✅ Stage 1: Resume Parsing (COMPLETE)

**Technology Stack:**
- **spaCy** (`en_core_web_sm`): Named Entity Recognition (NER) for extracting names, emails, phone numbers
- **BERT** (`dslim/bert-base-NER`): Advanced entity extraction for better accuracy
- **PyPDF2 / pdfplumber / PyMuPDF**: PDF text extraction with support for all font styles

**Features:**
- ✅ Extracts candidate name (only real data, no fake names)
- ✅ Extracts email and phone
- ✅ Extracts skills from resume text
- ✅ Extracts experience with structured parsing:
  - Current job with duration
  - Previous jobs with dates
  - Internships (with duration or "Completed")
  - Total experience calculation
- ✅ Extracts education information
- ✅ Handles all PDF font styles

**Location:** `backend/modules/resume_parser.py`

---

### ✅ Stage 2: Resume-JD Matching / ATS Scoring (COMPLETE)

**Technology Stack:**
- **Sentence-BERT** (`all-MiniLM-L6-v2` or `all-mpnet-base-v2`): Semantic similarity calculation
- **scikit-learn**: Cosine similarity for matching
- **Custom Logic**: Skill matching, experience matching, weighted scoring

**Features:**
- ✅ Semantic similarity between resume and job description (40% weight)
- ✅ Skill matching (40% weight)
- ✅ Experience matching (20% weight)
- ✅ Matched keywords extraction
- ✅ Human-readable explanations
- ✅ Role-based job descriptions (Full Stack, ML, Java Developer)

**Location:** `backend/modules/ats_scorer.py`

**API Endpoint:** `POST /api/resume/parse-and-score` (combines Stage 1 + Stage 2)

---

### ✅ Stage 3: Question Generation (COMPLETE)

**Technology Stack:**
- **Google Gemini** (`gemini-pro`): Primary question generation
- **Template-based fallback**: When Gemini is unavailable

**Features:**
- ✅ Generates role-specific MCQ questions
- ✅ Questions based on candidate skills and experience
- ✅ 10 questions per test
- ✅ 4 options per question (A, B, C, D)
- ✅ Correct answer identification
- ✅ Explanations for each question
- ✅ Test interface with timer (10 minutes)
- ✅ Results page with score and review

**Location:** `backend/modules/question_generator.py`

**API Endpoint:** `POST /api/questions/generate`

**Frontend:** `src/pages/QuestionGenerator.tsx` (Ready for Test → MCQ Test → Results)

---

## Data Flow (Stages 1-3)

### Stage 1: Resume Parsing Flow
```
Candidate Uploads PDF
    ↓
FastAPI receives file
    ↓
ResumeParser.parse()
    ├─→ Extract text (pdfplumber/PyMuPDF/PyPDF2)
    ├─→ Extract name (spaCy NER + BERT NER)
    ├─→ Extract email/phone (regex)
    ├─→ Extract skills (keyword matching + BERT)
    ├─→ Extract experience (structured parsing with date extraction)
    └─→ Extract education
    ↓
Returns structured data
```

### Stage 2: ATS Scoring Flow
```
Parsed Resume Data
    ↓
ATSScorer.calculate_score()
    ├─→ Get job description for role
    ├─→ Calculate semantic similarity (Sentence-BERT)
    ├─→ Calculate skill match
    ├─→ Calculate experience match
    └─→ Weighted average (40% + 40% + 20%)
    ↓
Returns: score, matched_keywords, explanation
```

### Stage 3: Question Generation Flow
```
Candidate clicks "Start Test"
    ↓
FastAPI receives request
    ↓
QuestionGenerator.generate()
    ├─→ Use Gemini API (if available)
    │   └─→ Generate role-specific MCQs
    └─→ Fallback to templates
    ↓
Returns 10 MCQ questions
    ↓
Frontend displays test interface
    ↓
Candidate answers questions
    ↓
Results calculated and displayed
```

## API Endpoints

### Stage 1 + 2: Combined Endpoint
```
POST /api/resume/parse-and-score
Body: multipart/form-data
  - file: PDF file
  - role: string (full-stack-developer | ml-developer | java-developer)

Response:
{
  "name": "John Doe",
  "email": "john@example.com",
  "phone": "123-456-7890",
  "skills": ["Python", "React", ...],
  "experience": "Current: Software Engineer at Company (2y 3m) | ...",
  "education": ["Bachelor's in CS"],
  "ats_score": 85.5,
  "matched_keywords": ["Python", "React", ...],
  "ats_explanation": "...",
  "job_title": "Full Stack Developer",
  "selected_role": "full-stack-developer"
}
```

### Stage 3: Question Generation
```
POST /api/questions/generate
Body: JSON
{
  "role": "Full Stack Developer",
  "skills": ["Python", "React", ...],
  "experience": "2 years of experience",
  "num_questions": 10
}

Response:
{
  "questions": [
    {
      "question": "What is React?",
      "options": ["A) Library", "B) Framework", ...],
      "correct_answer": "A",
      "explanation": "..."
    },
    ...
  ],
  "role": "Full Stack Developer"
}
```

## Frontend Pages

1. **Index (`/`)** - Resume upload, role selection, parsed data display
2. **ATS Results (`/ats-results`)** - ATS score, matched keywords, explanation
3. **Question Generator (`/question-generator`)** - Ready for Test → MCQ Test → Results

## Technology Stack Summary

### Frontend
- React + TypeScript
- Vite (build tool)
- Tailwind CSS
- shadcn/ui components
- React Router
- TanStack Query

### Backend
- FastAPI (Python)
- spaCy (NER)
- Transformers (BERT)
- Sentence-Transformers (Sentence-BERT)
- scikit-learn (cosine similarity)
- Google Gemini API (question generation)
- PyPDF2 / pdfplumber / PyMuPDF (PDF processing)

## Next Steps (Future Stages)

### Stage 4: AI Interview Evaluation
- Implement AI Interview module
- Use Gemini/LLaMA for answer evaluation
- Score candidate responses

### Stage 5: Explainability (XAI)
- Integrate SHAP for ATS score explanations
- Integrate LIME for model interpretability
- Generate explainability reports

### Stage 6: Fairness
- Integrate Fairlearn
- Check for bias in scoring
- Display fairness metrics

### Database Integration
- PostgreSQL for structured data
- ChromaDB/FAISS for embeddings storage
- Audit logs

### HR Dashboard
- Enhanced analytics
- Shortlist management
- Notifications system

## Current Status: ✅ Stages 1-3 COMPLETE

All three stages are fully implemented and working:
- ✅ Stage 1: Resume Parsing
- ✅ Stage 2: Resume-JD Matching (ATS Scoring)
- ✅ Stage 3: Question Generation

The system is ready for production use of these three stages!

