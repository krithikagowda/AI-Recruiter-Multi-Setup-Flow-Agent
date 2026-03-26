from utils.groq_client import call_llm
from utils.llm_json import parse_llm_json


def parse_resume(text):
    prompt = f"""
    Extract structured candidate info from the resume text.

    Resume:
    {text}

    Rules:
    - skills: array of individual technologies (one string per skill). No comma-joined blobs.
    - experience: prefer ONE concise plain-text summary (years if clear, current role and employer, date ranges).
      If the resume has multiple jobs, you MAY instead use an array of objects:
      {{"company": "", "role": "", "duration": "", "achievements": []}}
    - projects: array of short strings.

    Return STRICT JSON only (no markdown, no explanation):
    {{
      "name": "",
      "skills": [],
      "experience": "",
      "projects": []
    }}
    """

    response = call_llm(prompt, json_response=True)
    return parse_llm_json(response)