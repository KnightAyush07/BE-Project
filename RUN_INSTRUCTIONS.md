# How to Run Frontend and Backend

## 🚀 Quick Start Guide

### Option 1: Run Both in Separate Terminals (Recommended)

#### Terminal 1: Backend Server
```bash
# Navigate to project root
cd C:\Users\Ayush\Desktop\PROJECT

# Navigate to backend
cd backend

# Run backend server
python main.py
```

**Backend will run on:**
- Development mode: `http://localhost:8001` (API)
- API Docs: `http://localhost:8001/docs`

#### Terminal 2: Frontend Server
```bash
# Navigate to project root (if not already there)
cd C:\Users\Ayush\Desktop\PROJECT

# Install dependencies (first time only)
npm install

# Run frontend development server
npm run dev
```

**Frontend will run on:**
- `http://localhost:8000`
- Frontend proxies `/api` requests to backend on port 8001

---

### Option 2: Run Backend using npm script

#### Terminal 1: Backend (using npm)
```bash
# From project root
npm run dev:backend
```

#### Terminal 2: Frontend
```bash
# From project root
npm run dev
```

---

## 📋 Step-by-Step Instructions

### 1. First Time Setup

#### Backend Setup:
```bash
# Navigate to backend directory
cd backend

# Install Python dependencies
pip install -r requirements.txt

# Download spaCy model
python -m spacy download en_core_web_sm

# (Optional) Set Gemini API key
# Windows PowerShell:
$env:GEMINI_API_KEY="your_api_key_here"

# Windows CMD:
set GEMINI_API_KEY=your_api_key_here
```

#### Frontend Setup:
```bash
# From project root
npm install
```

### 2. Running the Application

#### Development Mode (Recommended)

**Terminal 1 - Backend:**
```bash
cd backend
python main.py
```

You should see:
```
🚀 Starting Backend API Server (Development Mode)
📍 Backend API: http://localhost:8001/api
📍 Backend Docs: http://localhost:8001/docs
💡 Frontend runs on port 8000 and proxies /api requests to backend on 8001
🌐 From user perspective: Everything accessible via http://localhost:8000

⏳ Loading ML models...
[INFO] Initializing ML modules...
[INFO] Loading Resume Parser (spaCy + BERT)...
[INFO] Loading ATS Scorer (Sentence-BERT)...
[INFO] Initializing Question Generator (Gemini)...
[INFO] All ML modules initialized successfully!
INFO:     Started server process
INFO:     Uvicorn running on http://0.0.0.0:8001
```

**Terminal 2 - Frontend:**
```bash
npm run dev
```

You should see:
```
  VITE v5.x.x  ready in xxx ms

  ➜  Local:   http://localhost:8000/
  ➜  Network: use --host to expose
```

### 3. Access the Application

- **Frontend (User Interface)**: http://localhost:8000
- **Backend API**: http://localhost:8001/api
- **API Documentation**: http://localhost:8001/docs

---

## 🔧 Production Mode

To run in production mode (backend serves frontend):

```bash
# 1. Build frontend
npm run build

# 2. Run backend in production mode
cd backend
python main.py --serve-frontend
```

Everything will be accessible on `http://localhost:8000`

---

## 🛠️ Troubleshooting

### Backend Issues

**Port already in use:**
```bash
# Kill process on port 8001 (Windows)
netstat -ano | findstr :8001
taskkill /PID <PID> /F
```

**ML models not loading:**
- Ensure spaCy model is installed: `python -m spacy download en_core_web_sm`
- Check internet connection (BERT model downloads on first use)

### Frontend Issues

**Port already in use:**
- Vite will automatically try the next available port
- Or change port in `vite.config.ts`

**Cannot connect to backend:**
- Ensure backend is running on port 8001
- Check `vite.config.ts` proxy configuration

---

## 📝 Summary

**Development Mode:**
- Frontend: `npm run dev` → http://localhost:8000
- Backend: `python main.py` (from backend/) → http://localhost:8001
- Frontend proxies API calls to backend

**Production Mode:**
- Build: `npm run build`
- Run: `python main.py --serve-frontend` (from backend/)
- Everything: http://localhost:8000

---

## 🎯 Quick Commands Reference

```bash
# Backend
cd backend && python main.py

# Frontend
npm run dev

# Both (using npm scripts)
npm run dev:backend  # Terminal 1
npm run dev           # Terminal 2
```

