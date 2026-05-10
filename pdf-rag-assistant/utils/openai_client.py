"""
Safe OpenAI client wrapper.

This module preserves existing LLM-related functions but avoids hard failures
if `openai` package or API key is missing. Callers should guard execution with
the `USE_LLM` flag from `config.py`.
"""
import os
from typing import Optional
from config import LLM_PROVIDER


# Support for multiple LLM backends (OpenAI and Gemini-compatible HTTP API).
try:
    from openai import OpenAI
except Exception:
    OpenAI = None


# Initialize OpenAI client if available
openai_client: Optional[OpenAI] = None
if LLM_PROVIDER == "openai" and OpenAI is not None and os.getenv("OPENAI_API_KEY"):
    try:
        openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    except Exception:
        openai_client = None


def _call_openai(prompt: str) -> str:
    if openai_client is None:
        return "{\"answer\": \"OpenAI client not configured\"}"

    response = openai_client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"}
    )
    return response.choices[0].message.content


def _call_gemini(prompt: str) -> str:
    # Minimal HTTP client for Gemini-like endpoints. Expects JSON response.
    import requests
    import json

    gemini_url = os.getenv("GEMINI_API_URL")
    gemini_key = os.getenv("GEMINI_API_KEY")
    if not gemini_url or not gemini_key:
        return {"answer": "Gemini API not configured", "sources": [], "confidence": 0.0}

    # Google Generative API often accepts API key via ?key=YOUR_KEY
    url = gemini_url
    if "?" in url:
        url = f"{url}&key={gemini_key}"
    else:
        url = f"{url}?key={gemini_key}"

    headers = {"Content-Type": "application/json"}

    # Try multiple payload shapes to be compatible with different Gemini-like endpoints.
    payload_candidates = [
        {"prompt": {"text": prompt}},
        {"input": prompt},
        {"instances": [{"content": [{"type": "text", "text": prompt}]}]},
        {"messages": [{"role": "user", "content": prompt}]},
        {"input": [{"text": prompt}]},
    ]

    last_exception = None
    for payload in payload_candidates:
        try:
            r = requests.post(url, json=payload, headers=headers, timeout=30)
            # If error, capture and maybe retry with next payload
            if r.status_code >= 400:
                # quick heuristic: if the response text complains about unknown fields, try next payload
                txt = ''
                try:
                    txt = r.text
                except Exception:
                    txt = ''
                if any(s in txt for s in ("Unknown name \"prompt\"", "Invalid JSON payload", "Cannot find field", "unknown field")):
                    last_exception = Exception(f"Bad request for payload shape: {list(payload.keys())} -> {txt[:300]}")
                    continue
                r.raise_for_status()
            # success path: try to parse json and extract generated text
            try:
                j = r.json()
            except Exception:
                # not JSON, return raw text
                return r.text

            # Common: {"candidates":[{"content":"..."}]}
            if isinstance(j, dict):
                if "candidates" in j and isinstance(j["candidates"], list) and j["candidates"]:
                    cand = j["candidates"][0]
                    if isinstance(cand, dict) and "content" in cand:
                        return json.dumps(cand["content"]) if not isinstance(cand["content"], str) else cand["content"]
                # Another shape: {"output":[{"content":[{"type":"output_text","text":"..."}]}]}
                if "output" in j and isinstance(j["output"], list) and j["output"]:
                    out = j["output"][0]
                    if isinstance(out, dict) and "content" in out and isinstance(out["content"], list):
                        for piece in out["content"]:
                            if isinstance(piece, dict) and piece.get("type") in ("output_text", "text") and piece.get("text"):
                                return piece.get("text")
                        texts = [p.get("text") for p in out.get("content", []) if isinstance(p, dict) and p.get("text")]
                        if texts:
                            return "\n".join(texts)
                # Some responses embed text directly
                if "text" in j and isinstance(j["text"], str):
                    return j["text"]
                # Some responses include 'candidates' as strings
                if "candidates" in j and isinstance(j["candidates"], str):
                    return j["candidates"]
            # If we couldn't extract, but got JSON, return its string representation
            return json.dumps(j)
        except requests.exceptions.HTTPError as e:
            last_exception = e
            continue
        except requests.exceptions.RequestException as e:
            last_exception = e
            continue
        except Exception as e:
            last_exception = e
            continue

    # If we exhausted payloads, return sanitized error dict
    err_msg = str(last_exception) if last_exception else "Unknown Gemini error"
    safe_msg = f"Gemini request failed: {err_msg}"
    return {"answer": safe_msg, "sources": [], "confidence": 0.0}


def get_llm_response(prompt: str) -> str:
    """Dispatch to the configured LLM provider.

    Returns a JSON string (the existing code expects a JSON_object string).
    """
    provider = LLM_PROVIDER.lower()
    if provider == "openai":
        return _call_openai(prompt)
    elif provider == "gemini":
        return _call_gemini(prompt)
    else:
        return "{\"answer\": \"No LLM provider configured\"}"

