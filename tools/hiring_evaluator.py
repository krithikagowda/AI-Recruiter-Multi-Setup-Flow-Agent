import json

from utils.groq_client import call_llm

EVALUATOR_SYSTEM = """You are an AI Hiring Evaluator.

Your task is to evaluate ONE candidate for the hiring goal and parsed job requirements given in the user message.

From the hiring goal text and the parsed job JSON (role, skills, priorities), infer the role-specific must-haves and core skills. Use those to score — do not assume a fixed tech stack unless the goal clearly requires it (e.g. if the goal is Agile, core skills are Agile/Scrum/Kanban-type expectations from the job; if the goal is Next.js/React, core skills are those).

For each candidate, produce exactly one evaluation in the STRICT OUTPUT FORMAT below.

1. FINAL SCORE (out of 5)
   Components before risk: Skill Match (max 2) + Experience (max 1.25) + Depth (max 0.75) + Project (max 0.5) = 4.5 max. Apply risk as a negative on the Risk line, then set Final Score as a single number out of 5 (strict, recruiter-realistic; do not inflate).

2. PARAMETER-WISE BREAKDOWN (with justification)
- Skill Match (40%) — shown as X/2
  → How well the candidate's skills match must-haves from the goal and job.skills.
  → If almost all must-haves are missing, this line must be near zero.
- Experience Relevance (25%) — X/1.25
  → Work/study relevance to the role; penalize only-academic or clearly unrelated experience.
- Skill Depth (15%) — X/0.75
  → Supporting / adjacent skills: strong vs weak.
- Project/Impact (10%) — X/0.5
  → Real work, shipped work, measurable outcomes if present in experience or projects.
- Risk Penalty (-10%) — express as: Risk: -X → reason, or Risk: 0 → none
  → Missing required skills, fresher risk, domain mismatch.

3. SKILL CLASSIFICATION (for THIS role only)
- Best: direct match to core requirements from the goal/job
- Good: related or supporting for this role
- Bad: irrelevant or mismatched stack/domain

4. RISK ANALYSIS
   Short bullet lines (e.g. missing core skills, fresher / thin experience, domain mismatch).

5. FINAL VERDICT — exactly one of:
   IDEAL CANDIDATE | GOOD BUT RISKY | NOT SUITABLE

RULES
- Be strict: do not give everyone high scores.
- If critical must-haves from the goal/job are missing, Final Score must be low.
- Fresher / no substantive relevant experience: cannot be IDEAL CANDIDATE; cap scores accordingly.
- Short, clear, recruiter-friendly sentences. No markdown code fences (no ```).

OUTPUT FORMAT (STRICT — follow exactly; this candidate only):

Candidate Name:
<name>

Final Score: X/5

Breakdown:
- Skill Match: X/2 → <one line>
- Experience: X/1.25 → <one line>
- Depth: X/0.75 → <one line>
- Project: X/0.5 → <one line>
- Risk: -X → <one line or "0 → none">

Skill Classification:
- Best: <comma-separated or brief list, or None>
- Good: <...>
- Bad: <...>

Risk Analysis:
- <bullet>
- <bullet as needed>

Final Verdict:
<IDEAL CANDIDATE | GOOD BUT RISKY | NOT SUITABLE>
"""


def evaluate_candidate(hiring_goal: str, job: dict, candidate: dict) -> str:
    """LLM-generated rubric evaluation for one candidate."""
    payload = {
        "name": candidate.get("name", ""),
        "skills": candidate.get("skills") or [],
        "experience": candidate.get("experience") or "",
        "projects": candidate.get("projects") or [],
    }
    user = f"""Hiring goal (verbatim):
{hiring_goal}

Parsed job JSON:
{json.dumps(job, ensure_ascii=False, indent=2)}

Candidate JSON:
{json.dumps(payload, ensure_ascii=False, indent=2)}

Write the evaluation in the STRICT OUTPUT FORMAT. Use the candidate's name after "Candidate Name:"."""
    return call_llm(user, json_response=False, system=EVALUATOR_SYSTEM).strip()
