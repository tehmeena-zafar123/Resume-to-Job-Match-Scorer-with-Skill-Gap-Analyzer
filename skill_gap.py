"""
skill_gap.py — Detects which important skills are mentioned in the job
description but missing from the resume, and ranks them by how often
they appear (a skill mentioned 5 times in the JD probably matters more
than one mentioned once).

This is what makes the project more than "just a similarity score" —
it gives the user something actionable to fix.
"""

import re

# A curated list of common tech skills/tools to scan for.
# (For a real product you'd expand this list or use NER, but a curated
# list is simpler, faster, and easier to explain in an interview.)
SKILL_KEYWORDS = [
    "python", "javascript", "typescript", "java", "react", "node.js", "nodejs",
    "express", "django", "flask", "fastapi", "mongodb", "postgresql", "mysql",
    "sql", "docker", "kubernetes", "aws", "azure", "gcp", "git", "ci/cd",
    "rest api", "graphql", "html", "css", "tailwind", "next.js", "redux",
    "machine learning", "deep learning", "tensorflow", "pytorch", "nlp",
    "data analysis", "pandas", "numpy", "scikit-learn", "agile", "scrum",
]

# A small mapping of skill -> one free learning resource.
# Easy to extend later with more skills/links.
LEARNING_RESOURCES = {
    "docker": "https://www.freecodecamp.org/news/the-docker-handbook/",
    "kubernetes": "https://kubernetes.io/docs/tutorials/kubernetes-basics/",
    "aws": "https://aws.amazon.com/getting-started/",
    "graphql": "https://graphql.org/learn/",
    "typescript": "https://www.typescriptlang.org/docs/handbook/intro.html",
    "next.js": "https://nextjs.org/learn",
    "tensorflow": "https://www.tensorflow.org/tutorials",
    "pytorch": "https://pytorch.org/tutorials/",
    "ci/cd": "https://www.freecodecamp.org/news/ci-cd-pipeline-explained/",
}

DEFAULT_RESOURCE = "https://www.freecodecamp.org/news/search/?query={query}"


def _count_occurrences(text: str, skill: str) -> int:
    """Counts how many times a skill keyword appears in a text (case-insensitive)."""
    pattern = re.escape(skill.lower())
    return len(re.findall(pattern, text.lower()))


def find_skill_gaps(resume_text: str, job_description: str) -> list[dict]:
    """
    Returns a list of skills that appear in the job description but
    NOT in the resume, sorted by how frequently they appear in the JD
    (most important / most-mentioned gaps first).
    """
    gaps = []

    for skill in SKILL_KEYWORDS:
        jd_count = _count_occurrences(job_description, skill)
        resume_count = _count_occurrences(resume_text, skill)

        if jd_count > 0 and resume_count == 0:
            resource = LEARNING_RESOURCES.get(
                skill, DEFAULT_RESOURCE.format(query=skill.replace(" ", "+"))
            )
            gaps.append({
                "skill": skill,
                "mentions_in_job": jd_count,
                "resource": resource,
            })

    # Most-mentioned missing skills first — these matter more to the employer
    gaps.sort(key=lambda g: g["mentions_in_job"], reverse=True)
    return gaps


if __name__ == "__main__":
    sample_resume = """
    Experienced developer skilled in JavaScript, React, Node.js, MongoDB,
    and Python. Built full-stack web applications. Familiar with REST APIs and Git.
    """

    sample_job = """
    Looking for a Full-Stack Developer with React, Node.js, and MongoDB
    experience. Must know Docker and AWS. Docker experience is required.
    TypeScript and GraphQL are a plus.
    """

    gaps = find_skill_gaps(sample_resume, sample_job)
    print("Missing skills (ranked by importance):")
    for g in gaps:
        print(f"  - {g['skill']} (mentioned {g['mentions_in_job']}x) -> {g['resource']}")
