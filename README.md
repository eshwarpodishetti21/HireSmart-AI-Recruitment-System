# HireSmart: AI Recruitment System

A web app that ranks resumes against a job description and suggests interview questions.
It runs on classic NLP (TF-IDF and skill matching), so it needs no API key.

## Features
- Upload several PDF, DOCX or TXT resumes at once
- Match score, matched skills and missing skills for each candidate
- Adjustable shortlist score and CSV export
- Interview questions based on each candidate's skill match

## How the score works
| Part | Weight |
|---|---|
| Required skills found in the resume | 60% |
| Text similarity (TF-IDF, cosine) | 25% |
| Years of experience against the minimum | 15% |

If the job description has no known skills, text similarity replaces the skill part.

## Tech stack
Python, Streamlit, scikit-learn, pandas, pypdf, python-docx

## Project structure
```
app.py              Web interface
matcher.py          Parsing and scoring
requirements.txt    Dependencies
sample_data/        Example job description and resumes
tests/              Unit tests
.streamlit/         Theme and upload limit
```

## Run locally (Python 3.10 or newer)
```bash
git clone https://github.com/eshwarpodishetti21/HireSmart-AI-Recruitment-System.git
cd HireSmart-AI-Recruitment-System
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```
Run the tests with `pip install pytest` and then `python -m pytest`.

## Deploy on Streamlit Community Cloud
1. Push this project to GitHub.
2. Sign in at https://share.streamlit.io with GitHub.
3. Create an app and choose this repository, branch `main`, file `app.py`.
4. Click **Deploy**.

GitHub Pages cannot host this app because it only serves static files.

## Limitations
- Skills come from a fixed list in `matcher.py`; add your own there.
- Scanned (image only) resumes are not read.
- The name is taken from the first line of the resume.
- Experience is read from phrases such as "2 years", not from date ranges.

## Responsible use
Scores are a screening aid, not a hiring decision. Review every resume yourself,
and get candidates' consent before uploading their data to a hosted app.
