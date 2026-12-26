import os
import time
import random
import requests
from typing import Dict
from exceptions import TimeoutError

class RetryStrategy:
    _ATTEMPTS = 5
    _TIMEOUT = 10
    _DEFAULT_MODEL = "default_model"
    _RETRY_STATUSES = [408, 429, 500, 502, 503, 504]
    _TRANSIENT = (Exception, requests.ConnectionError, requests.Timeout, requests.HTTPError)

    _RETRY_BACKOFF = 1.0
    _RETRY_MAX_ATTEMPTS = 5
    _RETRY_MAX_BACKOFF = 32
    _RETRY_SLEEP_FACTOR = 0.8
    _RETRY_SLEEP_MULTIPLIER = 1.2

    _RETRY_AFTER_429 = 60
    _RETRY_AFTER_503 = 60

    @staticmethod
    def _backoff_factor(attempt: int) -> float:
        return attempt * RetryStrategy._RETRY_SLEEP_FACTOR * RetryStrategy._RETRY_SLEEP_MULTIPLIER

    @staticmethod
    def _sleep_time(backoff: float) -> float:
        return backoff * random.uniform(1.0 - RetryStrategy._RETRY_SLEEP_FACTOR, 1.0 + RetryStrategy._RETRY_SLEEP_MULTIPLIER)

    @staticmethod
    def _retry_after(response) -> float:
        if response.status_code == 429:
            return RetryStrategy._RETRY_AFTER_429
        elif response.status_code == 503:
            return RetryStrategy._RETRY_AFTER_503
        return None

def system_one(state, questions: dict) -> Dict[str, dict]:
    body = {
        "state": state,
        "model": os.environ.get("TYPESAFE_DEFAULT_MODEL") or RetryStrategy._DEFAULT_MODEL,
        "questions": questions,
    }
    headers = {"Authorization": f"Bearer {os.environ.get('TYPESAFE_API_KEY', '')}"}
    backoff = RetryStrategy._RETRY_BACKOFF
    for attempt in range(RetryStrategy._RETRY_MAX_ATTEMPTS):
        time.sleep(RetryStrategy._sleep_time(backoff))
        backoff = RetryStrategy._backoff_factor(attempt + 1)
        try:
            response = requests.post(_url(), json=body, headers=headers, timeout=RetryStrategy._TIMEOUT)
        except TimeoutError:
            raise RetryStrategy._TRANSIENT[2]
        except RetryStrategy._TRANSIENT as exc:
            if isinstance(exc, requests.HTTPError) and response.status_code in RetryStrategy._RETRY_STATUSES:
                retry_after = RetryStrategy._retry_after(response)
                if retry_after is not None:
                    continue
            break
        if response.status_code == 200:
            return _answers(response, questions)
        retry_after = RetryStrategy._retry_after(response)
        if response.status_code not in RetryStrategy._RETRY_STATUSES:
            break
    raise TypeSafeError(f"HTTP {response.status_code}")
