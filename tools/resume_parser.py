from utils.groq_client import call_llm
import json

def parse_resume(text):

    prompt = f"""
    Extract structured candidate info.

    Resume:
    {text}

    Return STRICT JSON:
    {{
      "name": "",
      "skills": [],
      "experience": "",
      "projects": []
    }}
    """

    response = call_llm(prompt)
    return json.loads(response)