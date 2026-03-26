import os
from pathlib import Path

from tools.goal_parser import parse_goal
from tools.resume_parser import parse_resume
from tools.file_loader import load_resume
from tools.scorer import score_candidate
from tools.risk_analyzer import analyze_risk
from tools.strengths import extract_strengths
from tools.candidate_normalize import (
    normalize_experience,
    normalize_projects,
    normalize_skills,
)

# Supported file types
SUPPORTED_RESUME_EXTENSIONS = {".txt", ".pdf", ".docx"}


def run_agent(user_input, resume_dir="data/resumes"):

    print("🔍 Parsing job description...")
    job = parse_goal(user_input)

    results = []

    resume_path = Path(resume_dir)

    # Check if folder exists
    if not resume_path.exists():
        print("❌ Resume folder not found")
        return job, []

    print("📂 Loading resumes...")

    for file in resume_path.iterdir():

        # Skip unsupported files
        if file.suffix.lower() not in SUPPORTED_RESUME_EXTENSIONS:
            continue

        try:
            # ---------------- LOAD FILE ---------------- #
            text = load_resume(str(file))

            if not text or not text.strip():
                print(f"⚠️ Skipping empty file: {file.name}")
                continue

            # ---------------- PARSE RESUME ---------------- #
            candidate = parse_resume(text)

            # ---------------- NORMALIZE ---------------- #
            candidate["skills"] = normalize_skills(candidate.get("skills"))
            candidate["experience"] = normalize_experience(candidate.get("experience"))
            candidate["projects"] = normalize_projects(candidate.get("projects"))

            # Safe name handling
            name = candidate.get("name", "Unknown Candidate")

            # ---------------- SCORING ---------------- #
            score = score_candidate(candidate, job)

            # ---------------- RISK ---------------- #
            risks = analyze_risk(candidate, job)

            # ---------------- STRENGTHS ---------------- #
            strengths = extract_strengths(candidate, job)

            # ---------------- STORE RESULT ---------------- #
            results.append({
                "name": name,
                "score": score,
                "skills": candidate["skills"],
                "experience": candidate["experience"],
                "projects": candidate["projects"],
                "strengths": strengths,
                "risks": risks,
            })

        except Exception as e:
            print(f"❌ Error processing {file.name}: {e}")
            continue

    # ---------------- SORT RESULTS ---------------- #
    results.sort(key=lambda x: x["score"], reverse=True)

    print("✅ Processing complete")

    return job, results