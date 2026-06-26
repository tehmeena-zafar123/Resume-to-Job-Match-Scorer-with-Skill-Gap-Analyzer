"""
matcher.py — Core ML logic for Resume-Job matching.

This is the heart of the project: it prefers a pre-trained sentence-embedding
model and falls back to a lightweight pure-Python similarity score when the
optional ML dependencies are unavailable in the local environment.
"""

import math
import re
from collections import Counter

try:
    from sentence_transformers import SentenceTransformer
except ImportError:
    SentenceTransformer = None

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
except ImportError:
    TfidfVectorizer = None
    cosine_similarity = None

model = None
if SentenceTransformer is not None:
    try:
        print("Loading sentence-transformer model...")
        model = SentenceTransformer("all-MiniLM-L6-v2")
        print("Model loaded.")
    except Exception:
        model = None


def _tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9+#.]+", text.lower())


def _fallback_score(resume_text: str, job_description: str) -> float:
    resume_tokens = Counter(_tokenize(resume_text))
    job_tokens = Counter(_tokenize(job_description))

    if not resume_tokens or not job_tokens:
        return 0.0

    shared_weight = sum(min(resume_tokens[token], job_tokens[token]) for token in job_tokens)
    total_weight = sum(job_tokens.values())
    token_overlap = shared_weight / total_weight if total_weight else 0.0

    resume_set = set(resume_tokens)
    job_set = set(job_tokens)
    jaccard = len(resume_set & job_set) / len(resume_set | job_set)

    return (token_overlap * 0.7) + (jaccard * 0.3)


def get_match_score(resume_text: str, job_description: str) -> float:
    """
    Returns a 0-100 score representing how semantically similar
    the resume is to the job description.
    """
    if model is not None:
        # encode() turns text into a numeric vector (embedding) that captures meaning
        embeddings = model.encode([resume_text, job_description])

        # cosine_similarity measures the angle between the two vectors —
        # 1.0 means identical meaning, 0 means completely unrelated
        score = cosine_similarity([embeddings[0]], [embeddings[1]])[0][0]
    elif TfidfVectorizer is not None and cosine_similarity is not None:
        vectorizer = TfidfVectorizer(stop_words="english")
        tfidf_matrix = vectorizer.fit_transform([resume_text, job_description])
        score = cosine_similarity(tfidf_matrix[0], tfidf_matrix[1])[0][0]
    else:
        score = _fallback_score(resume_text, job_description)

    # Convert to a friendly 0-100 percentage
    return round(float(score) * 100, 2)


if __name__ == "__main__":
    # Quick manual test — run this file directly to sanity-check the logic
    sample_resume = """
    Experienced developer skilled in JavaScript, React, Node.js, MongoDB,
    and Python. Built full-stack web applications and worked on data
    analysis. Familiar with REST APIs and Git.
    """

    sample_job = """
    Looking for a Full-Stack Developer with React, Node.js, and MongoDB
    experience. Docker and AWS knowledge preferred. TypeScript a plus.
    """

    result = get_match_score(sample_resume, sample_job)
    print(f"\nMatch Score: {result}%")
