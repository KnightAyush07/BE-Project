@echo off
REM Backend startup script with Gemini API key for Windows

echo Starting AI Hiring Framework Backend with Gemini API...

REM Set Gemini API Key
set GEMINI_API_KEY=AIzaSyD5AfoiWS7v8ch2t6i1C0gN7uunrTDJtfc

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed. Please install Python 3.9+ first.
    pause
    exit /b 1
)

REM Start server
echo.
echo ========================================
echo Starting FastAPI server...
echo API will be available at: http://localhost:8000
echo API documentation: http://localhost:8000/docs
echo Gemini API key is configured!
echo ========================================
echo.
echo Press CTRL+C to stop the server
echo.

python main.py

pause

