import json
import re


def _strip_markdown_fence(text: str) -> str:
    text = text.strip()
    if not text.startswith("```"):
        return text
    # Drop opening ``` or ```json
    text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
    if "```" in text:
        text = text[: text.rfind("```")]
    return text.strip()


def parse_llm_json(raw: str | None) -> dict:
    """Parse a JSON object from LLM text (handles fences and leading/trailing prose)."""
    if raw is None or not str(raw).strip():
        raise ValueError(
            "LLM returned empty content. Check GROQ_API_KEY, network, and that the model is available."
        )
    s = _strip_markdown_fence(str(raw))
    start_obj = s.find("{")
    start_arr = s.find("[")
    if start_obj == -1 and start_arr == -1:
        raise ValueError(f"No JSON object or array found in response: {s[:300]!r}")

    if start_obj == -1 or (start_arr != -1 and start_arr < start_obj):
        idx = start_arr
    else:
        idx = start_obj

    decoder = json.JSONDecoder()
    try:
        obj, _ = decoder.raw_decode(s, idx)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON in LLM response: {e}. Snippet: {s[:400]!r}") from e

    if not isinstance(obj, dict):
        raise ValueError(f"Expected a JSON object, got {type(obj).__name__}")
    return obj
