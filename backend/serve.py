"""
Production server that serves both backend API and frontend.
Run this after building the frontend with 'npm run build'
"""
import uvicorn
from main import app
from pathlib import Path

if __name__ == "__main__":
    # Check if frontend is built
    frontend_dist = Path(__file__).parent.parent / "dist"
    if not frontend_dist.exists():
        print("⚠️  Warning: Frontend not built!")
        print("   Run 'npm run build' in the project root first.")
        print("   Serving API only for now...\n")
    else:
        print("✅ Frontend build found, serving full stack application\n")
    
    print("🚀 Starting AI Hiring Framework Server...")
    print("📍 Full Stack App: http://localhost:8000")
    print("📍 Backend API: http://localhost:8000/api")
    print("📍 API Docs: http://localhost:8000/docs")
    print("\n⏳ Loading ML models...\n")
    
    uvicorn.run(app, host="0.0.0.0", port=8000)

