from utils.groq_client import call_llm
import json

def parse_goal(user_input):

    prompt = f"""
    Extract hiring requirements.

    Input: {user_input}

    Return STRICT JSON:
    {{
      "role": "",
      "skills": [],
      "priorities": []
    }}
    """

    response = call_llm(prompt)
    return json.loads(response)