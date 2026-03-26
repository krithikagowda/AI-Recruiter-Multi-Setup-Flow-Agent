from utils.groq_client import call_llm
from utils.llm_json import parse_llm_json


def parse_goal(user_input):
    prompt = f"""
    Extract hiring requirements.

    Input: {user_input}

    Return STRICT JSON only (no markdown, no explanation):
    {{
      "role": "",
      "skills": [],
      "priorities": []
    }}
    """

    response = call_llm(prompt, json_response=True)
    return parse_llm_json(response)