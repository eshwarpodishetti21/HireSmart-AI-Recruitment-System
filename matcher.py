"""Resume parsing and scoring logic (no UI code here)."""
import io
import re

from docx import Document
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

SKILLS = [
    "python", "java", "javascript", "typescript", "c++", "c#", "sql", "html", "css",
    "react", "angular", "node.js", "django", "flask", "spring boot", "rest api",
    "machine learning", "deep learning", "nlp", "computer vision", "tensorflow",
    "pytorch", "scikit-learn", "pandas", "numpy", "data analysis", "power bi",
    "tableau", "excel", "mysql", "postgresql", "mongodb", "aws", "azure", "gcp",
    "docker", "kubernetes", "git", "linux", "ci/cd", "agile", "communication",
    "leadership", "teamwork", "problem solving",
]


def read_resume(filename, data):
    """Return the text of a PDF, DOCX or TXT file given as bytes."""
    name = filename.lower()
    if name.endswith(".pdf"):
        return "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(data)).pages)
    if name.endswith(".docx"):
        doc = Document(io.BytesIO(data))
        lines = [p.text for p in doc.paragraphs]
        lines += [c.text for t in doc.tables for r in t.rows for c in r.cells]
        return "\n".join(lines)
    return data.decode("utf-8", errors="ignore")


def find_skills(text):
    low = " ".join(text.lower().split())
    return {s for s in SKILLS
            if re.search(rf"(?<![a-z0-9+#]){re.escape(s)}(?![a-z0-9+#])", low)}


def find_years(text):
    pattern = r"(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)\b(?!\s*old)"
    return max((float(n) for n in re.findall(pattern, text.lower())), default=0.0)


def similarity(a, b):
    try:
        m = TfidfVectorizer(stop_words="english").fit_transform([a, b])
    except ValueError:  # no usable words
        return 0.0
    return float(cosine_similarity(m[0], m[1])[0, 0])


def find_email(text):
    m = re.search(r"[\w.+-]+@[\w-]+\.[\w.-]*\w", text)
    return m.group(0) if m else ""


def analyse(filename, text, job_text, required_years=0):
    wanted, have = find_skills(job_text), find_skills(text)
    text_score = similarity(job_text, text)
    skill_score = len(wanted & have) / len(wanted) if wanted else text_score
    years = find_years(text)
    exp_score = min(years / required_years, 1.0) if required_years else 1.0
    score = 100 * (0.6 * skill_score + 0.25 * text_score + 0.15 * exp_score)
    first = next((l.strip() for l in text.splitlines() if l.strip()), filename)
    return {
        "name": first[:60], "file": filename, "email": find_email(text),
        "score": round(score, 1), "years": years,
        "matched": sorted(wanted & have), "missing": sorted(wanted - have),
    }


def interview_questions(result):
    qs = [f"Describe a project where you used {s}. What was your part?"
          for s in result["matched"][:4]]
    qs += [f"The role needs {s}. How would you get up to speed on it?"
           for s in result["missing"][:3]]
    return qs or ["Walk me through the project you are most proud of."]
