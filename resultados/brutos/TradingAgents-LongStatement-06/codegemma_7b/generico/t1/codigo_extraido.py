import os
import random
import time

import requests

_DEFAULT_MODEL = "gpt-3.5-turbo"
_TIMEOUT = 60
_ATTEMPTS = 3
_TRANSIENT = (requests.exceptions.ConnectionError, requests.exceptions.Timeout)
_RETRY_STATUSES = (429, 500, 502, 503, 504)

def _url():
    return os.environ.get("TYPESAFE_API_ENDPOINT", "your_api_endpoint")

def _retry_after(response):
    return float(response.headers.get("Retry-After", 0))

def _answers(response, questions):
    return {question: answer for question, answer in zip(questions.keys(), response.json())}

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
        if response.status_code == 200:
            return _answers(response, questions)
        failure, retry_after = f"HTTP {response.status_code}", _retry_after(response)
        if response.status_code not in _RETRY_STATUSES:
            break
    raise TypeSafeError(failure)
