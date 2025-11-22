# Multi-Agent AI Hiring System - Project Structure & Tech Stack

## 📁 Project Structure

```
PROJECT/
├── frontend/                          # React Frontend Application
│   ├── src/
│   │   ├── components/               # React Components
│   │   │   ├── Header.tsx           # Navigation Header
│   │   │   ├── Footer.tsx           # Footer Component
│   │   │   ├── ResumeUpload.tsx     # Resume Upload Interface
│   │   │   ├── ParsedDetails.tsx    # Display Parsed Resume Data
│   │   │   └── ui/                  # shadcn/ui Component Library (40+ components)
│   │   ├── pages/                   # Application Pages
│   │   │   ├── Index.tsx            # Home/Upload Page
│   │   │   ├── ATSResults.tsx       # ATS Scoring Results
│   │   │   ├── HRDashboard.tsx      # HR Dashboard
│   │   │   ├── QuestionGenerator.tsx # Interview Questions
│   │   │   └── NotFound.tsx         # 404 Page
│   │   ├── hooks/                   # Custom React Hooks
│   │   ├── lib/                     # Utilities & API Client
│   │   │   ├── api.ts               # API Communication
│   │   │   └── utils.ts             # Helper Functions
│   │   ├── App.tsx                  # Main App Component
│   │   ├── main.tsx                 # Application Entry Point
│   │   └── index.css                # Global Styles
│   ├── public/                      # Static Assets
│   │   ├── favicon.png              # Application Icon
│   │   └── robots.txt               # SEO Configuration
│   ├── index.html                   # HTML Template
│   ├── package.json                 # Frontend Dependencies
│   ├── vite.config.ts               # Vite Configuration
│   ├── tailwind.config.ts           # Tailwind CSS Configuration
│   └── tsconfig.json                # TypeScript Configuration
│
├── backend/                         # Python Backend API
│   ├── modules/                     # Core ML/AI Modules
│   │   ├── resume_parser.py        # Resume Parsing Engine
│   │   ├── ml_resume_extractor.py  # ML-based Extraction
│   │   ├── ats_scorer.py           # ATS Scoring System
│   │   ├── question_generator.py   # Interview Question Generator
│   │   └── job_descriptions.py     # Job Description Management
│   ├── main.py                     # FastAPI Application
│   ├── serve.py                    # Production Server
│   ├── setup_models.py             # Model Initialization
│   ├── requirements.txt             # Python Dependencies
│   └── README.md                   # Backend Documentation
│
├── datasets/                        # Training Data
│   ├── gpt_dataset.csv             # 400 Tech Resume Samples
│   └── Resume.csv                  # 2,484 Diverse Resume Samples
│
└── Configuration Files
    ├── ARCHITECTURE.md              # System Architecture
    ├── README.md                    # Project Overview
    └── RUN_INSTRUCTIONS.md          # Setup Guide
```

---

## 🛠️ Complete Tech Stack

### 🎨 **Frontend Layer**

#### **Core Framework & Language**
- **React 18.3.1** - UI Framework
- **TypeScript 5.8.3** - Type Safety
- **Vite 5.4.19** - Build Tool & Dev Server

#### **UI Component Library**
- **shadcn/ui** - Modern Component System
- **Radix UI** - Accessible Primitive Components
  - Accordion, Alert, Dialog, Dropdown, Tabs, Toast, Tooltip, etc. (40+ components)
- **Lucide React 0.462.0** - Icon Library

#### **Styling & Design**
- **Tailwind CSS 3.4.17** - Utility-First CSS Framework
- **Tailwind CSS Animate** - Animation Utilities
- **PostCSS 8.5.6** - CSS Processing
- **Autoprefixer 10.4.21** - CSS Vendor Prefixing
- **@tailwindcss/typography** - Typography Plugin

#### **State Management & Data Fetching**
- **TanStack Query (React Query) 5.83.0** - Server State Management
- **React Hook Form 7.61.1** - Form Management
- **Zod 3.25.76** - Schema Validation

#### **Routing**
- **React Router DOM 6.30.1** - Client-Side Routing

#### **Data Visualization**
- **Recharts 2.15.4** - Chart Library

#### **Utilities**
- **clsx 2.1.1** - Conditional ClassNames
- **tailwind-merge 2.6.0** - Tailwind Class Merging
- **date-fns 3.6.0** - Date Manipulation
- **class-variance-authority 0.7.1** - Component Variants

#### **Development Tools**
- **ESLint 9.32.0** - Code Linting
- **TypeScript ESLint 8.38.0** - TS-Specific Linting
- **@vitejs/plugin-react-swc 3.11.0** - Fast React Refresh

---

### ⚙️ **Backend Layer**

#### **Web Framework**
- **FastAPI 0.104.1** - Modern Python Web Framework
- **Uvicorn 0.24.0** - ASGI Server
- **Python-Multipart 0.0.6** - File Upload Support

#### **API Features**
- **Pydantic 2.5.0** - Data Validation & Serialization
- **CORS Middleware** - Cross-Origin Resource Sharing
- **OpenAPI/Swagger** - Auto-Generated API Documentation

---

### 🤖 **ML/AI Layer**

#### **Natural Language Processing**
- **spaCy 3.7.2** - NLP Library
  - Models: `en_core_web_sm`, `en_core_web_md`
  - Used for: Named Entity Recognition (NER), Text Processing

#### **Transformer Models**
- **Transformers 4.35.2** - Hugging Face Transformers
- **PyTorch 2.2.0** - Deep Learning Framework
- **BERT Models**:
  - `dslim/bert-base-NER` - Named Entity Recognition
  - `dbmdz/bert-large-cased-finetuned-conll03-english` - Advanced NER

#### **Sentence Embeddings**
- **Sentence-Transformers 2.2.2** - Semantic Similarity
  - Used for: ATS Resume Scoring (Cosine Similarity)

#### **Machine Learning**
- **scikit-learn 1.3.2** - ML Algorithms & Utilities
- **NumPy 1.26.0** - Numerical Computing

#### **LangChain Integration**
- **LangChain 0.1.0** - LLM Orchestration Framework
- **LangChain Core 0.1.0** - Core Abstractions
- **LangChain Text Splitters 1.0.0** - Text Chunking

#### **Generative AI (Optional)**
- **Google Generative AI 0.3.1** - Gemini API Integration
  - Used for: Interview Question Generation

---

### 📄 **PDF Processing**

#### **Multiple PDF Libraries (for compatibility)**
- **PyPDF2 3.0.1** - Basic PDF Extraction
- **pdfplumber 0.10.0** - Advanced PDF Parsing (Best for fonts)
- **PyMuPDF (fitz) 1.23.0** - Fast PDF Processing

**Why Multiple?** Different PDFs use different encoding/fonts. We try each library in order for maximum compatibility.

---

### 🗄️ **Data & Storage**

#### **Training Datasets**
- **gpt_dataset.csv** - 400 tech-focused resumes
- **Resume.csv** - 2,484 diverse resumes across 24 categories

#### **Data Processing**
- **CSV** - Dataset format
- **In-Memory Processing** - No database required (stateless API)

---

## 🔄 **System Architecture & Data Flow**

### **Request Flow**

```
User Uploads Resume (PDF)
    ↓
Frontend (React) - ResumeUpload.tsx
    ↓
POST /api/parse-resume
    ↓
Backend (FastAPI) - main.py
    ↓
Resume Parser Module
    ├── Extract Text (PDF → Text)
    │   ├── Try pdfplumber (best font support)
    │   ├── Try PyMuPDF (fast)
    │   └── Fallback to PyPDF2
    │
    ├── Extract Features
    │   ├── Name (BERT NER + spaCy)
    │   ├── Email (Regex + PDF Hyperlinks)
    │   ├── Phone (Regex Patterns)
    │   ├── Skills (Pattern Matching + BERT)
    │   ├── Experience (Structured Parsing)
    │   └── Education (Section Detection)
    │
    └── ML Enhancement (Optional)
        └── ml_resume_extractor.py
            ├── LangChain Orchestration
            ├── spaCy Processing
            └── BERT NER
    ↓
Return Parsed Data (JSON)
    ↓
Frontend Display - ParsedDetails.tsx
```

### **ATS Scoring Flow**

```
Parsed Resume + Job Description
    ↓
ATS Scorer Module
    ├── Extract Skills from Resume
    ├── Extract Required Skills from JD
    ├── Generate Embeddings (Sentence-BERT)
    ├── Calculate Cosine Similarity
    └── Generate Score (0-100)
    ↓
Return ATS Score + Match Details
```

### **Question Generation Flow**

```
Resume + Job Description
    ↓
Question Generator Module
    ├── Use Gemini API (Google Generative AI)
    ├── Generate Technical Questions
    ├── Generate Behavioral Questions
    └── Return Question Set
    ↓
Frontend Display - QuestionGenerator.tsx
```

---

## 📦 **Key Modules Breakdown**

### **1. resume_parser.py**
**Purpose**: Core resume parsing engine
**Technologies**:
- spaCy (NLP)
- BERT NER (Entity Recognition)
- Regex Patterns (Email, Phone, Dates)
- PDF Processing (pdfplumber, PyMuPDF, PyPDF2)

**Features**:
- Multi-method PDF text extraction
- Email extraction from text + hyperlinks
- Skills extraction with education filtering
- Structured experience parsing
- Education section detection

### **2. ml_resume_extractor.py**
**Purpose**: ML-enhanced extraction using LangChain
**Technologies**:
- LangChain (Orchestration)
- spaCy (NLP)
- BERT NER (Advanced Entity Recognition)
- Text Splitting (Chunking)

**Features**:
- Chunked text processing
- Multi-model feature extraction
- Enhanced accuracy for complex resumes

### **3. ats_scorer.py**
**Purpose**: ATS (Applicant Tracking System) scoring
**Technologies**:
- Sentence-Transformers (Embeddings)
- Cosine Similarity (Matching)
- scikit-learn (Utilities)

**Features**:
- Skill matching
- Experience matching
- Overall compatibility score (0-100)

### **4. question_generator.py**
**Purpose**: Generate interview questions
**Technologies**:
- Google Generative AI (Gemini API)
- Prompt Engineering

**Features**:
- Technical questions based on skills
- Behavioral questions
- Role-specific questions

### **5. job_descriptions.py**
**Purpose**: Manage job descriptions
**Features**:
- Pre-defined job roles
- Custom job descriptions
- Skill requirements extraction

---

## 🚀 **Development & Deployment**

### **Development**
- **Frontend**: `npm run dev` (Port 8000)
- **Backend**: `python backend/main.py` (Port 8001)
- **Hot Reload**: Enabled for both

### **Production Build**
- **Frontend**: `npm run build` → `dist/` folder
- **Backend**: `python backend/serve.py --serve-frontend`
- **Single Server**: Backend serves frontend + API

### **Ports**
- **Frontend Dev**: 8000
- **Backend API**: 8001
- **Production**: 8000 (Backend serves everything)

---

## 📊 **Training Data Statistics**

### **gpt_dataset.csv**
- **Samples**: 400 resumes
- **Categories**: 8 tech roles
- **Focus**: Technology skills extraction

### **Resume.csv**
- **Samples**: 2,484 resumes
- **Categories**: 24 diverse roles
- **Focus**: General resume patterns

### **Combined Learning**
- **Total**: 2,884 resumes analyzed
- **Patterns Learned**:
  - Skills extraction (60+ technologies)
  - Experience patterns (2-44 years)
  - Section detection (Skills 99.6%, Education 99%, Experience 97.6%)
  - Common phrases ("proficient in", "skilled in", "expertise in")

---

## 🔐 **Security & Best Practices**

- **CORS**: Configured for cross-origin requests
- **File Validation**: PDF type checking
- **Error Handling**: Comprehensive try-catch blocks
- **Type Safety**: TypeScript on frontend, Pydantic on backend
- **API Documentation**: Auto-generated OpenAPI/Swagger docs

---

## 📈 **Performance Optimizations**

- **Model Loading**: Lazy initialization
- **Text Chunking**: Process large resumes in chunks
- **Caching**: React Query for API responses
- **Code Splitting**: Vite automatic code splitting
- **Tree Shaking**: Unused code elimination

---

## 🎯 **Key Features**

1. **Multi-PDF Library Support** - Handles various PDF formats
2. **ML-Enhanced Parsing** - BERT + spaCy for accuracy
3. **ATS Scoring** - Semantic similarity matching
4. **Question Generation** - AI-powered interview questions
5. **Modern UI** - shadcn/ui components with Tailwind CSS
6. **Type Safety** - Full TypeScript + Pydantic validation
7. **Dataset-Trained** - Patterns learned from 2,884 resumes

---

## 📝 **Summary**

This is a **full-stack AI-powered hiring system** with:
- **Frontend**: React + TypeScript + Tailwind CSS + shadcn/ui
- **Backend**: FastAPI + Python
- **ML/AI**: spaCy + BERT + Sentence-Transformers + LangChain + Gemini
- **PDF Processing**: Multiple libraries for compatibility
- **Training**: 2,884 resume samples for pattern learning

The system is designed to be **scalable**, **maintainable**, and **accurate** for real-world resume parsing and ATS scoring.

