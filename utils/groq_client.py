from groq import Groq
import os
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def call_llm(prompt, json_response: bool = False, system: str | None = None):
    kwargs = {}
    if json_response:
        kwargs["response_format"] = {"type": "json_object"}

    messages: list[dict[str, str]] = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages,
        **kwargs,
    )
    choice = response.choices[0]
    content = choice.message.content
    if not content or not str(content).strip():
        reason = getattr(choice, "finish_reason", None)
        raise ValueError(
            f"LLM returned empty content (finish_reason={reason!r}). "
            "Check API key, model name, and quota."
        )
    return content