@echo off
REM Backend startup script for Windows

echo Starting AI Hiring Framework Backend...

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed. Please install Python 3.9+ first.
    pause
    exit /b 1
)

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt

REM Check if spaCy model is installed
python -c "import spacy; spacy.load('en_core_web_sm')" 2>nul
if errorlevel 1 (
    echo Downloading spaCy model...
    python -m spacy download en_core_web_sm
)

REM Start server
echo Starting FastAPI server on http://localhost:8000
echo API documentation available at http://localhost:8000/docs
python main.py

pause

