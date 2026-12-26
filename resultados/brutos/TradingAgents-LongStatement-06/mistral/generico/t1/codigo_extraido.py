import os
import time
import random
import requests
from typing import Dict, Any
from urllib.parse import urlparse

class RetryAfter:
    def __init__(self, response):
        self.response = response

    def __call__(self):
        return int(self.response.headers.get('Retry-After', 0))

class TypeSafeError(Exception):
    pass

_DEFAULT_MODEL = "default_model"
_ATTEMPTS = 5
_TIMEOUT = 10
_TRANSIENT = (requests.ConnectionError, requests.Timeout, requests.RequestException)
_RETRY_STATUSES = (408, 500, 502, 503, 504)

def _url() -> str:
    return os.environ.get("TYPESAFE_URL", "https://api.typesafe.com")

def _answers(response: requests.Response, questions: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    return {question: response.json()[question] for question in questions}

def _retry_after(response: requests.Response) -> int:
    retry_after = RetryAfter(response)
    return retry_after() if retry_after else 0

def system_one(state: Any, questions: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    body = {
        "state": state,
        "model": os.environ.get("TYPESAFE_DEFAULT_MODEL", _DEFAULT_MODEL),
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
