def analyze_risk(candidate):

    risks = []

    if len(candidate["skills"]) < 2:
        risks.append("Low skill diversity")

    if "0" in candidate["experience"]:
        risks.append("Low experience")

    return risks