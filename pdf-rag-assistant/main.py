import json
from config import USE_LLM
from rag.retrieve import search
from rag.prompt import build_prompt
from utils.openai_client import get_llm_response
from models.schema import AnswerSchema


def answer_query(query):
    # Only run LLM flow when explicitly enabled
    if not USE_LLM:
        return {"answer": "LLM disabled. Enable USE_LLM to generate answers."}

    results = search(query, mode="Semantic", top_k=3)
    docs = results.get("documents", [[]])[0]
    prompt = build_prompt(query, docs)

    response = get_llm_response(prompt)

    # Normalize response: allow dict return, JSON string, or plain text.
    parsed = None
    if isinstance(response, dict):
        parsed = response
    else:
        # Try direct JSON parse
        try:
            parsed = json.loads(response)
        except Exception:
            # Attempt to extract a JSON object from within the text
            try:
                # Find first '{' and last '}' and parse the substring
                start = response.find('{')
                end = response.rfind('}')
                if start != -1 and end != -1 and end > start:
                    candidate = response[start:end+1]
                    parsed = json.loads(candidate)
            except Exception:
                parsed = None

    # Ensure we have a dict and fill any missing fields with sensible defaults
    if not isinstance(parsed, dict):
        parsed = {
            "answer": response if isinstance(response, str) else str(response),
            "sources": [],
            "confidence": 0.0,
        }
    else:
        # Fill missing keys when model returned a partial dict
        parsed.setdefault("answer", response if isinstance(response, str) else str(response))
        parsed.setdefault("sources", [])
        parsed.setdefault("confidence", 0.0)

    validated = AnswerSchema(**parsed)
    return validated.dict()
