from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
import os
from pathlib import Path

from modules.resume_parser import ResumeParser
from modules.ats_scorer import ATSScorer
from modules.question_generator import QuestionGenerator
from modules.job_descriptions import get_job_description, get_all_roles

app = FastAPI(title="AI Hiring Framework API", version="1.0.0")

# CORS middleware - Allow all origins since we're serving frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize modules
print("[INFO] Initializing ML modules...")
print("[INFO] Loading Resume Parser (spaCy + BERT)...")
resume_parser = ResumeParser()
print("[INFO] Loading ATS Scorer (Sentence-BERT)...")
ats_scorer = ATSScorer()
print("[INFO] Initializing Question Generator (Gemini)...")
question_generator = QuestionGenerator()
print("[INFO] All ML modules initialized successfully!")

# Path to frontend build (will be used after all routes are defined)
frontend_dist_path = Path(__file__).parent.parent / "dist"


class JobDescription(BaseModel):
    title: str
    description: str
    required_skills: List[str]
    experience_years: Optional[int] = None


class ResumeParseAndScoreRequest(BaseModel):
    role: str  # Required role for ATS scoring
    # File will be sent as multipart form data


class QuestionRequest(BaseModel):
    role: str
    skills: List[str]
    experience: str
    num_questions: int = 5


@app.get("/")
async def root():
    """Root endpoint - returns API info"""
    return {"message": "AI Hiring Framework API", "version": "1.0.0", "status": "running"}

@app.get("/api")
async def api_root():
    """API root endpoint"""
    return {"message": "AI Hiring Framework API", "endpoints": {
        "parse_and_score": "/api/resume/parse-and-score",
        "generate_questions": "/api/questions/generate",
        "health": "/api/health"
    }}


@app.post("/api/resume/parse-and-score")
async def parse_and_score_resume(
    file: UploadFile = File(...),
    role: str = Form(...),
    user_name: str = Form(default=None)  # Optional: user-entered name for verification
):
    """
    Parse resume and calculate ATS score in one ML operation.
    This uses ML models directly, not separate API calls.
    """
    try:
        print(f"[INFO] Received request: file={file.filename}, role={role}, user_name={user_name}")
        if not file.filename or not file.filename.endswith('.pdf'):
            raise HTTPException(status_code=400, detail="Only PDF files are supported")
        
        contents = await file.read()
        
        if len(contents) == 0:
            raise HTTPException(status_code=400, detail="Uploaded file is empty")
        
        if len(contents) > 10 * 1024 * 1024:  # 10MB limit
            raise HTTPException(status_code=400, detail="File size exceeds 10MB limit")
        
        # Step 1: Parse resume using ML (spaCy + BERT)
        print(f"[INFO] Parsing resume: {file.filename}")
        try:
            parsed_data = resume_parser.parse(contents, file.filename)
            print(f"[INFO] Resume parsed successfully. Skills: {len(parsed_data.get('skills', []))}, Experience: {parsed_data.get('experience', 'N/A')[:50]}")
        except Exception as parse_error:
            print(f"[ERROR] Resume parsing failed: {str(parse_error)}")
            import traceback
            traceback.print_exc()
            raise HTTPException(status_code=500, detail=f"Failed to parse resume: {str(parse_error)}")
        
        # Ensure all required fields are present
        if not parsed_data.get('skills'):
            parsed_data['skills'] = []
        if not parsed_data.get('education'):
            parsed_data['education'] = []
        if not parsed_data.get('experience'):
            parsed_data['experience'] = "Experience information not found"
        
        # Step 2: Get job description for the role
        try:
            jd = get_job_description(role)
            job_description_data = {
                "title": jd["title"],
                "description": jd["description"],
                "required_skills": jd["required_skills"],
                "experience_years": jd["experience_years"]
            }
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Invalid role: {role}")
        
        # Step 3: Calculate ATS score using ML (Sentence-BERT + cosine similarity)
        print(f"[INFO] Calculating ATS score for role: {role}")
        resume_data_for_scoring = {
            "name": parsed_data.get("name", ""),
            "email": parsed_data.get("email", ""),
            "skills": parsed_data.get("skills", []),
            "experience": parsed_data.get("experience", "")
        }
        
        try:
            # Verify ATS scorer model is loaded
            if ats_scorer.model is None:
                print("[WARNING] Sentence-BERT model not loaded, using fallback scoring")
            
            score, matched_keywords, explanation = ats_scorer.calculate_score(
                resume_data=resume_data_for_scoring,
                job_description=job_description_data
            )
            print(f"[INFO] ATS score calculated: {score:.2f}%, Matched keywords: {len(matched_keywords)}")
        except Exception as score_error:
            print(f"[ERROR] ATS scoring failed: {str(score_error)}")
            import traceback
            traceback.print_exc()
            raise HTTPException(status_code=500, detail=f"Failed to calculate ATS score: {str(score_error)}")
        
        # Name verification: Check if user-entered name matches extracted name
        extracted_name = parsed_data.get("name", "").strip()
        name_match = False
        name_warning = None
        
        print(f"[INFO] Name verification: user_name='{user_name}', extracted_name='{extracted_name}'")
        
        # Only verify if both names exist
        if user_name and user_name.strip() and extracted_name and extracted_name.strip():
            # Clean extracted name - remove corrupted characters like ##, ??, etc.
            import re
            cleaned_extracted_name = re.sub(r'[#?*]+', '', extracted_name)  # Remove #, ?, * characters
            cleaned_extracted_name = cleaned_extracted_name.strip()
            
            # Normalize names for comparison (lowercase, remove extra spaces)
            normalized_user_name = " ".join(user_name.strip().lower().split())
            normalized_extracted_name = " ".join(cleaned_extracted_name.lower().split())
            
            print(f"[INFO] Cleaned extracted name: '{cleaned_extracted_name}' (original: '{extracted_name}')")
            print(f"[INFO] Normalized names - User: '{normalized_user_name}', Extracted: '{normalized_extracted_name}'")
            
            # Calculate similarity using word matching
            user_words = normalized_user_name.split()
            extracted_words = normalized_extracted_name.split()
            user_words_set = set(user_words)
            extracted_words_set = set(extracted_words)
            
            # Calculate match percentage based on common words
            match_percentage = 0
            if user_words_set and extracted_words_set:
                common_words = user_words_set.intersection(extracted_words_set)
                total_unique_words = user_words_set.union(extracted_words_set)
                match_percentage = (len(common_words) / len(total_unique_words)) * 100 if total_unique_words else 0
                
                print(f"[INFO] Name match analysis: {len(common_words)} common words out of {len(total_unique_words)} total, {match_percentage:.1f}% match")
            
            # Check for exact match (after cleaning)
            if normalized_user_name == normalized_extracted_name:
                name_match = True
                print(f"[INFO] ✅ Name exact match: User entered '{user_name}' matches extracted '{extracted_name}'")
            # Check if one name contains the other (partial match)
            elif normalized_user_name in normalized_extracted_name or normalized_extracted_name in normalized_user_name:
                name_match = True
                print(f"[INFO] ✅ Name partial match (contains): User entered '{user_name}' partially matches extracted '{extracted_name}'")
            # Check if last names match (common case: first name corrupted but last name matches)
            elif len(user_words) >= 2 and len(extracted_words) >= 2:
                user_last_name = user_words[-1]  # Last word is usually last name
                extracted_last_name = extracted_words[-1]
                if user_last_name == extracted_last_name:
                    # Last names match - likely the same person even if first name is corrupted
                    name_match = True
                    print(f"[INFO] ✅ Name match (last name): User entered '{user_name}' matches extracted '{extracted_name}' (last name: '{user_last_name}')")
            # Check if match percentage is >= 50% (half match or more)
            elif match_percentage >= 50:
                name_match = True
                print(f"[INFO] ✅ Name partial match ({match_percentage:.1f}%): User entered '{user_name}' matches extracted '{extracted_name}'")
            # Check if at least one word matches (for cases like "Tanmay" vs "##y")
            elif len(common_words) > 0 and len(user_words) >= 2 and len(extracted_words) >= 2:
                # If we have at least one matching word and both names have 2+ words, likely a match
                name_match = True
                print(f"[INFO] ✅ Name match (word overlap): User entered '{user_name}' matches extracted '{extracted_name}' (common words: {common_words})")
            else:
                # NO MATCH - Show strong warning
                name_match = False
                name_warning = f"⚠️ WARNING: The name you entered ('{user_name}') does NOT match the name found in the resume ('{extracted_name}'). This may not be your resume. Please upload the correct resume."
                print(f"[WARNING] ⚠️  Name mismatch detected! ({match_percentage:.1f}% match)")
                print(f"[WARNING]    User entered: '{user_name}'")
                print(f"[WARNING]    Resume shows: '{extracted_name}'")
                print(f"[WARNING]    Normalized comparison: '{normalized_user_name}' vs '{normalized_extracted_name}'")
        elif user_name and user_name.strip() and (not extracted_name or not extracted_name.strip()):
            # User entered name but ML couldn't extract one - this is okay, use user name
            print(f"[INFO] No name extracted from resume, using user-entered name: '{user_name}'")
            name_match = True  # Consider it a match if we can't verify
        elif not user_name or not user_name.strip():
            # No user name provided - use extracted name
            print(f"[INFO] No user name provided, using extracted name: '{extracted_name}'")
        
        # Use user-entered name if it matches (even partially >= 50%), otherwise use extracted name
        display_name = extracted_name if (extracted_name and extracted_name.strip()) else (user_name.strip() if (user_name and user_name.strip()) else "")
        if user_name and user_name.strip() and name_match:
            display_name = user_name.strip()  # Use user-entered name if it matches (exact, contains, or >= 50%)
            print(f"[INFO] Using user-entered name for display: '{display_name}' (match={name_match})")
        else:
            print(f"[INFO] Using extracted name for display: '{display_name}' (match={name_match})")
        
        # Combine results - ensure all fields are present and properly formatted
        result = {
            "name": display_name,  # Use matched name or extracted name
            "extracted_name": extracted_name,  # Original extracted name for reference
            "email": parsed_data.get("email", ""),
            "phone": parsed_data.get("phone", ""),
            "skills": parsed_data.get("skills", []),
            "experience": parsed_data.get("experience", ""),
            "education": parsed_data.get("education", []),
            "ats_score": score,
            "matched_keywords": matched_keywords,
            "ats_explanation": explanation,
            "job_title": job_description_data["title"],
            "selected_role": role,
            "raw_text": parsed_data.get("raw_text", "")[:1000] if parsed_data.get("raw_text") else "",
            "name_match": name_match,  # Whether names matched
            "name_warning": name_warning if name_warning else None  # Warning message if names don't match (None instead of empty string)
        }
        
        print(f"[INFO] Returning result:")
        print(f"      Display Name: {result['name'][:50] if result['name'] else 'N/A'}")
        print(f"      Extracted Name: {result['extracted_name'][:50] if result['extracted_name'] else 'N/A'}")
        print(f"      Name Match: {name_match}")
        print(f"      Name Warning: {name_warning[:100] if name_warning else 'None'}")
        print(f"      Email: {result['email'][:50] if result['email'] else 'N/A'}")
        print(f"      Skills: {len(result['skills'])}")
        print(f"      Education: {len(result['education'])}")
        
        return JSONResponse(content=result)
        
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_details = str(e)
        print(f"[ERROR] ⚠️ Error in parse-and-score: {error_details}")
        print(f"[ERROR] Full traceback:")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error processing resume: {error_details}")


# Removed separate ATS scoring endpoint - now combined with resume parsing


@app.post("/api/questions/generate")
async def generate_questions(request: QuestionRequest):
    """
    Generate role-specific MCQ questions using GenAI.
    """
    try:
        questions = question_generator.generate(
            role=request.role,
            skills=request.skills,
            experience=request.experience,
            num_questions=request.num_questions
        )
        
        return JSONResponse(content={
            "questions": questions,
            "role": request.role
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating questions: {str(e)}")


@app.get("/api/job-descriptions/{role}")
async def get_job_description_by_role(role: str):
    """
    Get job description for a specific role.
    """
    try:
        jd = get_job_description(role)
        return JSONResponse(content=jd)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.get("/api/job-descriptions")
async def list_all_roles():
    """
    Get list of all available roles.
    """
    return JSONResponse(content={
        "roles": get_all_roles(),
        "job_descriptions": {role: get_job_description(role) for role in get_all_roles()}
    })


@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "modules": {
        "resume_parser": "ready",
        "ats_scorer": "ready",
        "question_generator": "ready",
        "job_descriptions": "ready"
    }}


# Serve frontend static files (MUST be after all API routes)
# Only set up in production mode when dist folder exists
# In development, Vite handles frontend serving, so we skip this
# Check if we're in production mode (dist exists AND --serve-frontend flag)
import sys
production_mode = frontend_dist_path.exists() and "--serve-frontend" in sys.argv

if production_mode:
    try:
        # Serve static assets (JS, CSS, images, etc.)
        assets_path = frontend_dist_path / "assets"
        if assets_path.exists():
            app.mount("/assets", StaticFiles(directory=str(assets_path)), name="assets")
        
        # Serve index.html for all non-API routes (SPA routing)
        # This must be the LAST route to catch all unmatched paths
        @app.get("/{full_path:path}")
        async def serve_frontend(full_path: str):
            # Explicitly skip API routes, docs, and static assets
            if (full_path.startswith("api/") or 
                full_path == "api" or
                full_path.startswith("docs") or 
                full_path.startswith("redoc") or 
                full_path.startswith("openapi.json") or
                full_path.startswith("assets/") or
                full_path == ""):
                raise HTTPException(status_code=404, detail="Not found")
            
            # Serve index.html for all other routes (React Router will handle routing)
            index_path = frontend_dist_path / "index.html"
            if index_path.exists():
                return FileResponse(str(index_path))
            raise HTTPException(status_code=404, detail="Frontend not found")
    except Exception as e:
        print(f"Warning: Could not set up frontend serving: {e}")


if __name__ == "__main__":
    import sys
    
    # Check if frontend is built (production mode)
    frontend_dist = Path(__file__).parent.parent / "dist"
    production_mode = frontend_dist.exists() and "--serve-frontend" in sys.argv
    
    if production_mode:
        print("🚀 Starting Full Stack Server (Production Mode)")
        print("📍 Frontend + Backend: http://localhost:8000")
        print("📍 API: http://localhost:8000/api")
        print("📍 Docs: http://localhost:8000/docs")
        port = 8000
    else:
        print("🚀 Starting Backend API Server (Development Mode)")
        print("📍 Backend API: http://localhost:8001/api")
        print("📍 Backend Docs: http://localhost:8001/docs")
        print("💡 Frontend runs on port 8000 and proxies /api requests to backend on 8001")
        print("🌐 From user perspective: Everything accessible via http://localhost:8000")
        port = 8001
    
    print("\n⏳ Loading ML models...\n")
    uvicorn.run(app, host="0.0.0.0", port=port)

