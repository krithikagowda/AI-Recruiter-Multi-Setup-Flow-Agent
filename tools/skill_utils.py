import re


def norm_skill(s: str) -> str:
    """Normalize for comparison (e.g. next.js vs nextjs)."""
    return re.sub(r"[^a-z0-9+#]+", "", s.lower())


def skill_matches(required: str, candidate_skills: list[str]) -> bool:
    req = norm_skill(required)
    if not req:
        return True
    for c in candidate_skills:
        cn = norm_skill(c)
        if not cn:
            continue
        if req == cn or req in cn or cn in req:
            return True
    return False
