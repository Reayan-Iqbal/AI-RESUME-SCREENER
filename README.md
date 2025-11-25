# AI Resume Screening System

This project provides a simple AI-powered resume screening system using FastAPI.
A user uploads a PDF or DOCX resume and pastes a job description; the system
returns a similarity score, matched skills, missing skills, strength sentences,
and suggestions.

## Project structure

- `backend/` - FastAPI backend
  - `app.py` - main API
  - `utils/` - parsing and NLP utilities
  - `models/` - pydantic models
  - `requirements.txt` - Python dependencies
- `frontend/` - simple HTML + JS frontend
  - `index.html` - UI
  - `app.js` - frontend logic

## Requirements

- Python 3.10+
- Recommended to use a virtual environment

## Install

Open PowerShell and run:

```powershell
cd backend; python -m venv .venv; .\.venv\Scripts\Activate.ps1; pip install -r requirements.txt
```

Note: `sentence-transformers` is optional but recommended for semantic scoring.

## Run backend (development)

From `backend` folder run:

```powershell
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

## Serve frontend

You can open `frontend/index.html` in a browser directly, or serve it with a simple HTTP server:

```powershell
cd frontend; python -m http.server 5500
```

Then open `http://localhost:5500` in your browser.

## Usage

- Upload a PDF or DOCX resume
- Paste the job description
- Optionally toggle semantic scoring (SBERT)
- Click `Analyze`

The frontend will call `POST http://localhost:8000/screen` and display results.

## Extensibility ideas

- Rank multiple resumes
- Persist candidate profiles in PostgreSQL
- Generate a PDF report
- Add authentication for HR users
- Improve parsing using OCR for scanned PDFs

## Notes

- The parsing and skills extraction use lightweight heuristics and TF-IDF.
- For better semantic matching, install `sentence-transformers` and select the
  semantic option in the UI.
