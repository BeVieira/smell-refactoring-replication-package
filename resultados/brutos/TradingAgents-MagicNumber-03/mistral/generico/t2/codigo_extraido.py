import os
import time
import random
import requests
from typing import Dict, Any
from urllib.parse import urlparse
from functools import lru_cache

class RetryAfter:
    def __call__(self, attempts: int, backoff: float, retry_after: float) -> float:
        if attempts > 1:
            time.sleep(retry_after if retry_after is not None else backoff * random.uniform(0.8, 1.2))
            backoff *= 2
        return backoff

class TypeSafeError(Exception):
    pass

_DEFAULT_MODEL = "default_model"
_ATTEMPTS = 5
_TIMEOUT = 10
_TRANSIENT = (requests.ConnectionError, requests.Timeout, requests.HTTPError)
_RETRY_STATUSES = (429, 500, 502, 503, 504)

_RETRY_AFTER_DELAY = 1.0
_RETRY_AFTER_FUNCTION = lru_cache(maxsize=None)(RetryAfter)

def _url() -> str:
    return os.environ.get("TYPESAFE_URL", "https://api.typesafe.com")

def _answers(response: requests.Response, questions: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    return {question: response.json()[question] for question in questions}

def _retry_after(response: requests.Response) -> float:
    return _RETRY_AFTER_FUNCTION(len(_ATTEMPTS), _RETRY_AFTER_DELAY, response.status_code)

def system_one(state: Any, questions: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    body = {
        "state": state,
        "model": os.environ.get("TYPESAFE_DEFAULT_MODEL") or _DEFAULT_MODEL,
        "questions": questions,
    }
    headers = {"Authorization": f"Bearer {os.environ.get('TYPESAFE_API_KEY', '')}"}
    for attempt in range(_ATTEMPTS):
        try:
            response = requests.post(_url(), json=body, headers=headers, timeout=_TIMEOUT)
        except requests.RequestException as exc:
            if isinstance(exc, _TRANSIENT):
                continue
            raise TypeSafeError(f"Request exception: {exc}")
        if response.status_code == 200:
            return _answers(response, questions)
        raise TypeSafeError(f"HTTP {response.status_code}") from None
