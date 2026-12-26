import pandas as pd
import streamlit as st

from matcher import analyse, find_skills, interview_questions, read_resume

st.set_page_config(page_title="HireSmart", page_icon="🧭", layout="wide")
st.title("HireSmart")
st.write("Rank resumes against a job description and prepare for interviews.")

left, right = st.columns(2)
with left:
    job = st.text_area("Job description", height=220,
                       placeholder="Paste the role, duties and required skills")
    required = st.number_input("Minimum years of experience", 0, 30, 0)
with right:
    files = st.file_uploader("Resumes (PDF, DOCX or TXT)",
                             type=["pdf", "docx", "txt"], accept_multiple_files=True)
    cutoff = st.slider("Shortlist score", 0, 100, 60)

if st.button("Rank candidates", type="primary"):
    st.session_state.pop("results", None)
    if not job.strip() or not files:
        st.warning("Add a job description and at least one resume.")
    else:
        results = []
        for f in files:
            try:
                text = read_resume(f.name, f.getvalue())
            except Exception:
                st.error(f"Could not read {f.name}. Save it again as PDF or DOCX.")
                continue
            if not text.strip():
                st.error(f"{f.name} has no readable text (it may be a scanned image).")
                continue
            results.append(analyse(f.name, text, job, required))
        st.session_state.results = sorted(results, key=lambda r: -r["score"])
        if not find_skills(job):
            st.info("No known skills found in the job description, so ranking "
                    "relies on text similarity. Add skills to matcher.py.")

results = st.session_state.get("results")
if results:
    def safe(value):  # stop spreadsheet formula injection in the CSV
        return "'" + value if value.startswith(("=", "+", "-", "@")) else value

    table = pd.DataFrame([{
        "Candidate": safe(r["name"]), "Email": safe(r["email"]), "Score": r["score"],
        "Years": r["years"], "Shortlisted": r["score"] >= cutoff,
        "Matched skills": ", ".join(r["matched"]),
        "Missing skills": ", ".join(r["missing"]),
    } for r in results])
    st.subheader("Ranking")
    st.dataframe(table, hide_index=True)
    st.download_button("Download CSV", table.to_csv(index=False),
                       "hiresmart_ranking.csv", "text/csv")

    st.subheader("Interview questions")
    i = st.selectbox("Candidate", range(len(results)),
                     format_func=lambda n: f"{results[n]['name']} ({results[n]['file']})")
    for q in interview_questions(results[i]):
        st.markdown(f"- {q}")
    st.caption("Scores are a screening aid. A person should review every resume "
               "before any hiring decision.")
