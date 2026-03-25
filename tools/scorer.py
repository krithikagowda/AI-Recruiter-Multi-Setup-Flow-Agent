def score_candidate(candidate, job):

    score = 0

    for skill in job["skills"]:
        if skill.lower() in [s.lower() for s in candidate["skills"]]:
            score += 2

    if "react" in [s.lower() for s in candidate["skills"]]:
        score += 1

    return score