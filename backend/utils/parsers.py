from fastapi import UploadFile
from typing import Tuple
from io import BytesIO
import re

import pdfplumber
import docx


async def parse_resume(file: UploadFile) -> str:
    """Parse uploaded resume (PDF or DOCX) and return cleaned text.

    This function reads the uploaded file into memory and extracts text.
    It performs light cleaning to remove excessive whitespace and common
    page headers/footers like page numbers.
    """
    filename = file.filename.lower()
    raw = await file.read()
    text = ""

    if filename.endswith(".pdf"):
        with pdfplumber.open(BytesIO(raw)) as pdf:
            pages = []
            for p in pdf.pages:
                page_text = p.extract_text() or ""
                pages.append(page_text)
            text = "\n".join(pages)
    elif filename.endswith(".docx"):
        doc = docx.Document(BytesIO(raw))
        paragraphs = [p.text for p in doc.paragraphs]
        text = "\n".join(paragraphs)
    else:
        raise ValueError("Unsupported file type")

    # Basic cleaning
    # Remove repeated header/footer patterns (simple heuristics)
    # Remove lines that look like "Page 1 of 3" or are just numbers
    lines = []
    for line in text.splitlines():
        s = line.strip()
        if not s:
            continue
        if re.match(r"^page\s*\d+", s.lower()):
            continue
        if re.match(r"^\d+$", s):
            continue
        lines.append(s)

    cleaned = "\n".join(lines)
    # Collapse multiple whitespace
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned.strip()
