import re
from typing import Any


def _format_work_entry(entry: dict) -> str:
    parts: list[str] = []
    role = entry.get("role") or entry.get("title") or entry.get("position")
    company = entry.get("company") or entry.get("employer")
    duration = entry.get("duration") or entry.get("dates") or entry.get("period")
    if role:
        parts.append(str(role).strip())
    if company:
        parts.append(str(company).strip())
    if duration:
        parts.append(str(duration).strip())
    achievements = entry.get("achievements") or entry.get("highlights")
    if isinstance(achievements, list) and achievements:
        parts.append(str(achievements[0]).strip())
    elif achievements:
        parts.append(str(achievements).strip())
    return " — ".join(p for p in parts if p)


def normalize_experience(value: Any) -> str:
    """Flatten LLM output: str, list of str/dict, or a single dict."""
    if value is None:
        return ""
    if isinstance(value, dict):
        return _format_work_entry(value)
    if isinstance(value, list):
        chunks: list[str] = []
        for x in value:
            if x is None:
                continue
            if isinstance(x, dict):
                s = _format_work_entry(x)
                if s:
                    chunks.append(s)
            else:
                s = str(x).strip()
                if s:
                    chunks.append(s)
        return "; ".join(chunks)
    s = str(value).strip()
    return s


def normalize_skills(value: Any) -> list[str]:
    """Ensure a list of skill strings; split comma-separated entries."""
    if value is None:
        return []
    if isinstance(value, str):
        parts = re.split(r"[,;]|(?:\s*/\s*)", value)
        return [p.strip() for p in parts if p.strip()]
    if isinstance(value, list):
        out: list[str] = []
        for item in value:
            if item is None:
                continue
            if isinstance(item, dict):
                label = item.get("name") or item.get("skill") or item.get("technology")
                if label:
                    out.append(str(label).strip())
                continue
            if isinstance(item, str) and ("," in item or ";" in item or "/" in item):
                out.extend(normalize_skills(item))
            else:
                s = str(item).strip()
                if s:
                    out.append(s)
        return out
    s = str(value).strip()
    return [s] if s else []


def normalize_projects(value: Any) -> list[str]:
    """Plain list of project / achievement strings for reporting."""
    if value is None:
        return []
    if isinstance(value, list):
        out: list[str] = []
        for p in value:
            if p is None:
                continue
            if isinstance(p, dict):
                title = p.get("name") or p.get("title") or p.get("description")
                chunk = " — ".join(
                    str(x).strip()
                    for x in (title, p.get("summary"))
                    if x and str(x).strip()
                )
                out.append(chunk or str(p).strip())
            else:
                s = str(p).strip()
                if s:
                    out.append(s)
        return out
    s = str(value).strip()
    return [s] if s else []
