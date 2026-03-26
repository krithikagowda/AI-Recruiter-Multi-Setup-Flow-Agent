import streamlit as st
import os
import shutil
from agent import run_agent
from tools.file_loader import load_resume
from tools.hiring_evaluator import evaluate_candidate

st.title("🤖 AI Hiring Decision Agent")

# ---------------- STEP 4.1: JOB DESCRIPTION ---------------- #

st.subheader("📄 Job Description")

jd_text = st.text_area("Paste Job Description here")

jd_file = st.file_uploader(
    "Or upload JD file (optional)",
    type=["txt", "pdf"]
)

# ---------------- STEP 4.2: RESUME UPLOAD ---------------- #

st.subheader("📂 Upload Resumes")

uploaded_resumes = st.file_uploader(
    "Upload multiple resumes",
    accept_multiple_files=True
)

# ---------------- STEP 4.3: ANALYZE BUTTON ---------------- #

if st.button("🚀 Analyze Candidates"):

    # Check if resumes are uploaded
    if not uploaded_resumes:
        st.warning("Please upload resumes")
        st.stop()

    # ---------------- STEP 4.4: HANDLE JD ---------------- #

    jd = jd_text

    if jd_file is not None:
        temp_jd_path = f"temp_jd_{jd_file.name}"

        with open(temp_jd_path, "wb") as f:
            f.write(jd_file.getbuffer())

        jd = load_resume(temp_jd_path)

    if not jd:
        st.warning("Please provide a job description")
        st.stop()

    # ---------------- STEP 4.5: SAVE RESUMES ---------------- #

    temp_dir = "temp_resumes"

    # Delete old temp folder if exists
    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir)

    os.makedirs(temp_dir)

    for file in uploaded_resumes:
        with open(os.path.join(temp_dir, file.name), "wb") as f:
            f.write(file.getbuffer())

    # ---------------- STEP 4.6: RUN AI ---------------- #

    with st.spinner("Analyzing candidates (parsing resumes, scoring)..."):
        job, results = run_agent(jd, resume_dir=temp_dir)

    st.success("Analysis Complete ✅")

    # ---------------- STEP 4.7: SHOW RESULTS (match CLI / main.py format) ---------------- #

    st.subheader("🏆 Ranked Candidates")

    if not results:
        st.warning("No candidates returned. Check resumes and try again.")
        st.stop()

    for i, r in enumerate(results):
        strengths = r.get("strengths") or []
        risks = r.get("risks") or []
        skills = r.get("skills") or []

        if i == 0:
            st.success("⭐ Top Candidate")

        st.markdown(f"### {i + 1}. {r.get('name', 'Unknown Candidate')}")
        st.markdown(f"**Score:** {r.get('score', 0)}")
        st.markdown(
            f"**Skills:** {', '.join(skills) if skills else 'None'}"
        )
        exp = (r.get("experience") or "").strip()
        if exp:
            st.markdown(f"**Experience:** {exp}")
        st.markdown(
            f"**Strengths:** {', '.join(strengths) if strengths else 'None'}"
        )
        st.markdown(
            f"**Risks:** {', '.join(risks) if risks else 'None'}"
        )
        st.divider()

    # ---------------- STEP 4.8: RUBRIC (same structure as CLI / main.py) ---------------- #

    st.subheader("📋 Hiring evaluations (rubric)")
    st.caption(
        "Structured evaluation per candidate: Final Score, breakdown, skill classification, risks, verdict."
    )

    with st.spinner("Generating structured evaluations…"):
        for r in results:
            report = evaluate_candidate(jd, job, r)
            st.text(report)
            st.text("-" * 50)