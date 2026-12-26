import os
import time
import random
import requests

class TypeSafeError(Exception):
    pass

_TRANSIENT = (requests.ConnectionError, requests.Timeout)
_RETRY_STATUSES = (429, 500, 502, 503, 504)
_ATTEMPTS = 5
_TIMEOUT = 10
_DEFAULT_MODEL = "default_model"
_BACKOFF_MULTIPLIER = 2
_RETRY_AFTER_HEADER = "Retry-After"

def _url():
    return "https://api.typesafe.com/ask"

def _retry_after(response):
    return float(response.headers.get(_RETRY_AFTER_HEADER, 0))

def _answers(response, questions):
    return {q: response.json().get(q) for q in questions}

def system_one(state, questions: dict) -> dict[str, dict]:
    """Ask ``questions`` about ``state``; return the answers keyed by question name.

    Rate-limit and overload responses and dropped connections are retried with
    backoff, honouring ``Retry-After``; any other failure raises
    ``TypeSafeError`` at once.
    """
    body = {
        "state": state,
        "model": os.environ.get("TYPESAFE_DEFAULT_MODEL") or _DEFAULT_MODEL,
        "questions": questions,
    }
    headers = {"Authorization": f"Bearer {os.environ.get('TYPESAFE_API_KEY', '')}"}
    backoff = 1.0
    retry_after = None
    for attempt in range(_ATTEMPTS):
        if attempt:
            time.sleep(retry_after if retry_after is not None else backoff * random.uniform(0.8, 1.2))
            backoff *= _BACKOFF_MULTIPLIER
        try:
            response = requests.post(_url(), json=body, headers=headers, timeout=_TIMEOUT)
        except requests.RequestException as exc:
            failure, retry_after = type(exc).__name__, None
            if isinstance(exc, _TRANSIENT):
                continue
            break
        if response.status_code == 200:
            return _answers(response, questions)
        failure, retry_after = f"HTTP {response.status_code}", _retry_after(response)
        if response.status_code not in _RETRY_STATUSES:
            break
    raise TypeSafeError(failure)
