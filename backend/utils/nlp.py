from typing import List
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np


def extract_candidate_skills(job_description: str, top_n: int = 20) -> List[str]:
    """Extract top candidate keywords/skills from a job description using TF-IDF.

    Returns a list of the top_n feature terms from the JD.
    """
    vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), max_features=5000)
    X = vec.fit_transform([job_description])
    feature_names = np.array(vec.get_feature_names_out())
    if X.shape[1] == 0:
        return []
    scores = X.toarray()[0]
    top_indices = scores.argsort()[::-1][:top_n]
    keywords = [feature_names[i] for i in top_indices if scores[i] > 0]
    # normalize simple punctuation
    keywords = [re.sub(r"[^A-Za-z0-9+\-# ]+", "", k).strip() for k in keywords]
    return [k for k in keywords if k]


def tfidf_cosine_score(resume_text: str, jd_text: str) -> float:
    """Compute cosine similarity between resume and job description using TF-IDF vectors.

    Returns a float in range [0,1].
    """
    vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), max_features=10000)
    docs = [resume_text, jd_text]
    X = vec.fit_transform(docs)
    if X.shape[0] < 2 or X.shape[1] == 0:
        return 0.0
    sim = cosine_similarity(X[0:1], X[1:2])[0][0]
    return float(sim)


def sbert_score(resume_text: str, jd_text: str) -> float:
    """Compute semantic similarity using Sentence-BERT (if installed).

    The function returns similarity in [0,1]. If sentence-transformers is
    not installed, it raises an ImportError.
    """
    try:
        from sentence_transformers import SentenceTransformer
    except Exception as e:
        raise ImportError("sentence-transformers not installed") from e

    model = SentenceTransformer("all-MiniLM-L6-v2")
    emb = model.encode([resume_text, jd_text], convert_to_numpy=True)
    a, b = emb[0], emb[1]
    denom = (np.linalg.norm(a) * np.linalg.norm(b))
    if denom == 0:
        return 0.0
    sim = np.dot(a, b) / denom
    return float(sim)


def get_strength_sentences(resume_text: str, jd_keywords: List[str], top_k: int = 3) -> List[str]:
    """Return top-k resume sentences that are most relevant to JD keywords.

    Simple overlap scoring: count how many keywords appear in the sentence.
    """
    if not resume_text:
        return []
    # naive sentence split
    sentences = re.split(r'(?<=[.!?])\s+', resume_text)
    kw_set = set([k.lower() for k in jd_keywords])
    scored = []
    for s in sentences:
        words = re.findall(r"\w+", s.lower())
        if not words:
            continue
        overlap = kw_set.intersection(words)
        score = len(overlap)
        scored.append((score, s.strip()))
    scored = sorted(scored, key=lambda x: x[0], reverse=True)
    top = [s for score, s in scored[:top_k] if score > 0]
    # If none had overlap, fall back to first few sentences
    if not top:
        return [s.strip() for s in sentences[:top_k] if s.strip()]
    return top


def generate_suggestions(missing_skills: List[str]) -> List[str]:
    """Generate plain-language suggestions for missing skills."""
    suggestions = []
    if not missing_skills:
        suggestions.append("Resume matches the job description well. Emphasize measurable achievements and keywords.")
        return suggestions

    suggestions.append("Consider adding or emphasizing the following skills/keywords in your resume:")
    for ms in missing_skills[:10]:
        suggestions.append(f"- Include `{ms}` with a brief example or project where you used it.")

    suggestions.append("Also consider tailoring your summary and bullet points to reflect the job requirements and metrics.")
    return suggestions
