import os
import time
import random
import requests
from typing import Dict, Any
from urllib.parse import urlparse
from functools import lru_cache
from exceptions import TimeoutError

class RetryAfter:
    BASE_DELAY = 1.0

    def __init__(self, attempts: int, backoff: float):
        self.attempts = attempts
        self.backoff = backoff
        self.backoff_multiplier = 2

    def __call__(self, retry_after: float) -> float:
        if self.attempts > 1:
            time.sleep(self.backoff * self.backoff_multiplier ** (self.attempts - 1) * retry_after)
            self.backoff_multiplier *= 2
        return self.backoff

class TypeSafeError(Exception):
    pass

DEFAULT_MODEL = "default_model"
ATTEMPTS = 5
TIMEOUT = 10
TRANSIENT_EXCEPTIONS = (requests.ConnectionError, requests.Timeout, requests.HTTPError)
RETRY_STATUSES = (429, 500, 502, 503, 504)

RETRY_AFTER_DELAY = 1.0
RETRY_AFTER_FUNCTION = lru_cache(maxsize=None)(RetryAfter)

def _url() -> str:
    return os.environ.get("TYPESAFE_URL", "https://api.typesafe.com")

def _answers(response: requests.Response, questions: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    return {question: response.json()[question] for question in questions}

def _retry_after(response: requests.Response) -> float:
    return RETRY_AFTER_FUNCTION(ATTEMPTS, RETRY_AFTER_DELAY, response.status_code)

def _get_default_model() -> str:
    return DEFAULT_MODEL if not os.environ.get("TYPESAFE_DEFAULT_MODEL") else os.environ.get("TYPESAFE_DEFAULT_MODEL")

def system_one(state: Any, questions: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    body = {
        "state": state,
        "model": _get_default_model(),
        "questions": questions,
    }
    headers = {"Authorization": f"Bearer {os.environ.get('TYPESAFE_API_KEY', '')}"}
    retry_after = RETRY_AFTER_DELAY
    for attempt in range(ATTEMPTS):
        try:
            response = requests.post(_url(), json=body, headers=headers, timeout=TIMEOUT + retry_after)
            response.raise_for_status()
        except (requests.RequestException, TimeoutError) as exc:
            if isinstance(exc, TRANSIENT_EXCEPTIONS):
                retry_after = _retry_after(response)
                continue
            raise TypeSafeError(f"Request exception: {exc}")
        return _answers(response, questions)

    raise TypeSafeError(f"HTTP {response.status_code}")
