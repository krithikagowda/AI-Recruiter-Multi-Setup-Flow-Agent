import re

from tools.candidate_normalize import normalize_experience
from tools.skill_utils import skill_matches


def _extract_years(experience: str) -> float | None:
    if not experience or not str(experience).strip():
        return None
    m = re.search(r"(\d+(?:\.\d+)?)\s*(?:\+)?\s*(?:year|yr)s?\b", str(experience).lower())
    if m:
        return float(m.group(1))
    return None


def _looks_like_current_role(exp_str: str) -> bool:
    """Avoid 'Low experience' when the candidate clearly has an ongoing role."""
    if not exp_str:
        return False
    low = exp_str.lower()
    return "present" in low or "current" in low or "ongoing" in low


def _resume_text_blob(candidate: dict) -> str:
    parts: list[str] = []
    name = candidate.get("name")
    if name:
        parts.append(str(name))
    exp = normalize_experience(candidate.get("experience"))
    if exp:
        parts.append(exp)
    projects = candidate.get("projects") or []
    if isinstance(projects, list):
        parts.extend(str(p) for p in projects)
    else:
        parts.append(str(projects))
    return " ".join(parts).lower()


def analyze_risk(candidate: dict, job: dict) -> list[str]:
    risks: list[str] = []
    skills = candidate.get("skills") or []
    if not isinstance(skills, list):
        skills = []

    job_skills = job.get("skills") or []
    if not isinstance(job_skills, list):
        job_skills = []

    missing: list[str] = []
    for skill in job_skills:
        label = str(skill).strip()
        if not label:
            continue
        if not skill_matches(label, skills):
            missing.append(label.lower())

    if missing:
        # Readable line order follows job order; labels lowercased like sample output
        risks.append(f"Missing skills: {', '.join(missing)}")

    if len(skills) < 2:
        risks.append("Low skill diversity")

    exp_str = normalize_experience(candidate.get("experience"))
    years = _extract_years(exp_str)
    ongoing = _looks_like_current_role(exp_str)

    if years is None and not exp_str:
        risks.append("Experience not specified or unclear")
    elif years is not None and years <= 1 and not ongoing:
        risks.append("Low experience")
    elif (
        years is None
        and not ongoing
        and (
            re.search(r"\b0\s+years?\b", exp_str.lower())
            or "no experience" in exp_str.lower()
        )
    ):
        risks.append("Low experience")

    blob = _resume_text_blob(candidate)
    if ("frequent" in blob or "frequently" in blob) and (
        "job" in blob or "chang" in blob or "switch" in blob or "turnover" in blob
    ):
        risks.append("Resume signals job-change or stability concerns")

    return risks
