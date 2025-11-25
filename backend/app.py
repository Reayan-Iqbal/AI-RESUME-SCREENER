from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from fastapi.responses import JSONResponse

from utils.parsers import parse_resume
from utils.nlp import (
    extract_candidate_skills,
    tfidf_cosine_score,
    sbert_score,
    get_strength_sentences,
    generate_suggestions,
)

app = FastAPI(title="AI Resume Screening System")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ScreenResponse(BaseModel):
    score: float
    matched_skills: List[str]
    missing_skills: List[str]
    strengths: List[str]
    suggestions: List[str]


@app.post("/screen", response_model=ScreenResponse)
async def screen(
    resume: UploadFile = File(...),
    job_description: str = Form(...),
    use_semantic: Optional[bool] = Form(False),
):
    """Accepts a resume file and job description; returns analysis."""
    # Validate file type
    if not resume.filename.lower().endswith((".pdf", ".docx")):
        raise HTTPException(status_code=400, detail="Only PDF or DOCX files are supported")

    try:
        text = await parse_resume(resume)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to parse resume: {e}")

    # Extract skills / keywords from job description
    jd_keywords = extract_candidate_skills(job_description, top_n=25)

    # Score
    try:
        if use_semantic:
            similarity = sbert_score(text, job_description)
        else:
            similarity = tfidf_cosine_score(text, job_description)
    except Exception:
        # Fallback to TF-IDF
        similarity = tfidf_cosine_score(text, job_description)

    score_0_100 = round(float(similarity) * 100, 2)

    # Matched / missing skills
    resume_words = set([w.lower().strip(".,()[]") for w in text.split()])
    matched = [kw for kw in jd_keywords if kw.lower() in resume_words]
    missing = [kw for kw in jd_keywords if kw not in matched]

    strengths = get_strength_sentences(text, jd_keywords, top_k=4)

    suggestions = generate_suggestions(missing)

    response = {
        "score": score_0_100,
        "matched_skills": matched,
        "missing_skills": missing,
        "strengths": strengths,
        "suggestions": suggestions,
    }

    return JSONResponse(status_code=200, content=response)


@app.get("/")
def root():
    return {"message": "AI Resume Screening System. POST /screen to use."}
