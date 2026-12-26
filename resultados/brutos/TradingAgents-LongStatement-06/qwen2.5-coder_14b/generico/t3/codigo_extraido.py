import os
import time
import random
import requests

class TypeSafeError(Exception):
    pass

_DEFAULT_MODEL = "default_model"
_ATTEMPTS = 5
_TIMEOUT = 10
_TRANSIENT = (requests.ConnectionError, requests.Timeout)
_RETRY_STATUSES = (429, 500, 502, 503, 504)

def _url():
    return "https://api.typesafe.com/ask"

def _retry_after(response):
    return float(response.headers.get("Retry-After", 0))

def _answers(response, questions):
    return {q: response.json().get(q) for q in questions}

def _build_request_body(state, questions):
    return {
        "state": state,
        "model": os.environ.get("TYPESAFE_DEFAULT_MODEL") or _DEFAULT_MODEL,
        "questions": questions,
    }

def _build_request_headers():
    return {"Authorization": f"Bearer {os.environ.get('TYPESAFE_API_KEY', '')}"}

def _handle_response(response, questions):
    if response.status_code == 200:
        return _answers(response, questions)
    return None, _retry_after(response)

def system_one(state, questions: dict) -> dict[str, dict]:
    """Ask ``questions`` about ``state``; return the answers keyed by question name.

    Rate-limit and overload responses and dropped connections are retried with
    backoff, honouring ``Retry-After``; any other failure raises
    ``TypeSafeError`` at once.
    """
    body = _build_request_body(state, questions)
    headers = _build_request_headers()
    backoff, retry_after = 1.0, None
    for attempt in range(_ATTEMPTS):
        if attempt:
            time.sleep(retry_after if retry_after is not None else backoff * random.uniform(0.8, 1.2))
            backoff *= 2
        try:
            response = requests.post(_url(), json=body, headers=headers, timeout=_TIMEOUT)
        except requests.RequestException as exc:
            failure, retry_after = type(exc).__name__, None
            if isinstance(exc, _TRANSIENT):
                continue
            break
        answers, retry_after = _handle_response(response, questions)
        if answers:
            return answers
        if response.status_code not in _RETRY_STATUSES:
            break
    raise TypeSafeError(failure)
