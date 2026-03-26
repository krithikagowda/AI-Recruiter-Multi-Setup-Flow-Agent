from tools.skill_utils import skill_matches


def extract_strengths(candidate: dict, job: dict) -> list[str]:
    strengths: list[str] = []
    skills = candidate.get("skills") or []
    if not isinstance(skills, list):
        skills = []

    job_skills = job.get("skills") or []
    if not isinstance(job_skills, list):
        job_skills = []

    matched_labels: list[str] = []
    for skill in job_skills:
        label = str(skill).strip()
        if not label:
            continue
        if skill_matches(label, skills):
            matched_labels.append(label)

    if matched_labels:
        strengths.append(f"Strong in {', '.join(matched_labels)}")

    if skill_matches("react", skills):
        only_react_matched = len(matched_labels) == 1 and skill_matches(
            "react", matched_labels
        )
        if not only_react_matched:
            strengths.append("Good React experience")

    return strengths
