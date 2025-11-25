from pydantic import BaseModel
from typing import List


class ScreenResponse(BaseModel):
    score: float
    matched_skills: List[str]
    missing_skills: List[str]
    strengths: List[str]
    suggestions: List[str]
