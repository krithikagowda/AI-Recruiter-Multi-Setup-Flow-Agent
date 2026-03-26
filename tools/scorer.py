from tools.skill_utils import skill_matches


def score_candidate(candidate, job):

    score = 0
    skills = candidate.get("skills") or []
    if not isinstance(skills, list):
        skills = []

    job_skills = job.get("skills") or []
    if not isinstance(job_skills, list):
        job_skills = []

    for skill in job_skills:
        label = str(skill).strip()
        if not label:
            continue
        if skill_matches(label, skills):
            score += 2

    if skill_matches("react", skills):
        score += 1

    return score
