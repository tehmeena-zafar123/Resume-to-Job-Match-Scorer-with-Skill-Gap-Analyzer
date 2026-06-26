"""
main.py — FastAPI backend entry point.

Two API endpoints:
    POST /analyze-text   -> takes resume text + job description as plain text
    POST /analyze-pdf    -> takes an uploaded PDF resume + job description text

The frontend is served from the same FastAPI app so the whole folder can be
deployed as one service.
"""

import io
from pathlib import Path
from fastapi import FastAPI, UploadFile, Form, HTTPException, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from fastapi.responses import FileResponse
import pdfplumber

from matcher import get_match_score
from skill_gap import find_skill_gaps

app = FastAPI(title="Resume-Job Match Analyzer")

BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR / "frontend"

# Allow the React frontend (running on a different port) to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # in production, restrict this to your actual frontend URL
    allow_methods=["*"],
    allow_headers=["*"],
)


class AnalyzeTextRequest(BaseModel):
    resume_text: str
    job_description: str


def build_analysis_response(resume_text: str, job_description: str) -> dict:
    """Shared logic used by both endpoints so we don't repeat ourselves."""
    if not resume_text.strip() or not job_description.strip():
        raise HTTPException(status_code=400, detail="Resume text and job description cannot be empty.")

    score = get_match_score(resume_text, job_description)
    gaps = find_skill_gaps(resume_text, job_description)

    return {
        "match_score": score,
        "missing_skills": gaps,
        "total_gaps_found": len(gaps),
    }


@app.post("/analyze-text")
def analyze_text(payload: AnalyzeTextRequest):
    """Week 1-2 endpoint: works with plain pasted text, no file upload needed yet."""
    return build_analysis_response(payload.resume_text, payload.job_description)


@app.post("/analyze-pdf")
async def analyze_pdf(job_description: str = Form(...), resume_file: UploadFile = File(...)):
    """Week 3 endpoint: accepts an actual PDF resume upload."""
    if resume_file is None:
        raise HTTPException(status_code=400, detail="No resume file uploaded.")

    if not resume_file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    pdf_bytes = await resume_file.read()

    try:
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            resume_text = "\n".join(page.extract_text() or "" for page in pdf.pages)
    except Exception:
        raise HTTPException(status_code=400, detail="Could not read the PDF file. Is it corrupted?")

    if not resume_text.strip():
        raise HTTPException(status_code=400, detail="No text could be extracted from this PDF.")

    return build_analysis_response(resume_text, job_description)


@app.get("/")
def health_check():
    index_file = FRONTEND_DIR / "index.html"
    if index_file.exists():
        return FileResponse(index_file)

    return {"status": "Resume Matcher API is running"}


@app.get("/styles.css")
def frontend_styles():
    return FileResponse(FRONTEND_DIR / "styles.css")


@app.get("/app.js")
def frontend_script():
    return FileResponse(FRONTEND_DIR / "app.js")
