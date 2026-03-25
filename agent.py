import os
from tools.goal_parser import parse_goal
from tools.resume_parser import parse_resume
from tools.file_loader import load_resume
from tools.scorer import score_candidate
from tools.risk_analyzer import analyze_risk

def run_agent(user_input):

    print("Parsing goal...")
    job = parse_goal(user_input)

    results = []

    print("Loading resumes...")
    for file in os.listdir("data/resumes"):

        file_path = f"data/resumes/{file}"
        text = load_resume(file_path)

        if not text.strip():
            continue

        candidate = parse_resume(text)

        score = score_candidate(candidate, job)
        risks = analyze_risk(candidate)

        results.append({
            "name": candidate["name"],
            "score": score,
            "skills": candidate["skills"],
            "risks": risks
        })

    results.sort(key=lambda x: x["score"], reverse=True)

    return results