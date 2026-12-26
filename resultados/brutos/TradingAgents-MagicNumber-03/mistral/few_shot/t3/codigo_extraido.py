import os
import time
import random
import requests
from typing import Dict
from exceptions import TimeoutError, TypeSafeError
from enum import Enum

class RetryStatus(Enum):
    TIMEOUT = 1
    TRANSIENT = 2
    HTTP_ERROR = 3

class RetryStrategy:
    ATTEMPTS = 5
    TIMEOUT = 10
    DEFAULT_MODEL = "default_model"
    RETRY_STATUSES = [RetryStatus.HTTP_ERROR, RetryStatus.TIMEOUT]
    TRANSIENT = (Exception, requests.ConnectionError, requests.Timeout, requests.HTTPError)

    RETRY_BACKOFF = 1.0
    RETRY_MAX_ATTEMPTS = 5
    RETRY_MAX_BACKOFF = 32
    RETRY_SLEEP_FACTOR = 0.8
    RETRY_SLEEP_MULTIPLIER = 1.2

    RETRY_AFTER_429 = 60
    RETRY_AFTER_503 = 60

    @staticmethod
    def backoff_factor(attempt: int) -> float:
        return attempt * RetryStrategy.RETRY_SLEEP_FACTOR * RetryStrategy.RETRY_SLEEP_MULTIPLIER

    @staticmethod
    def sleep_time(backoff: float) -> float:
        return backoff * random.uniform(1.0 - RetryStrategy.RETRY_SLEEP_FACTOR, 1.0 + RetryStrategy.RETRY_SLEEP_MULTIPLIER)

    @staticmethod
    def retry_after(response) -> float:
        if response.status_code == 429:
            return RetryStrategy.RETRY_AFTER_429
        elif response.status_code == 503:
            return RetryStrategy.RETRY_AFTER_503
        return None

    @staticmethod
    def retry_status(exc) -> RetryStatus:
        if isinstance(exc, TimeoutError):
            return RetryStrategy.RETRY_STATUSES[RetryStatus.TIMEOUT]
        return RetryStrategy.RETRY_STATUSES[RetryStrategy.TRANSIENT.index(type(exc))]

def system_one(state, questions: dict) -> Dict[str, dict]:
    body = {
        "state": state,
        "model": os.environ.get("TYPESAFE_DEFAULT_MODEL") or RetryStrategy.DEFAULT_MODEL,
        "questions": questions,
    }
    headers = {"Authorization": f"Bearer {os.environ.get('TYPESAFE_API_KEY', '')}"}
    backoff = RetryStrategy.RETRY_BACKOFF
    for attempt in range(RetryStrategy.RETRY_MAX_ATTEMPTS):
        time.sleep(RetryStrategy.sleep_time(backoff))
        backoff = RetryStrategy.backoff_factor(attempt + 1)
        try:
            response = requests.post(_url(), json=body, headers=headers, timeout=RetryStrategy.TIMEOUT)
        except TimeoutError:
            raise RetryStrategy.retry_status(RetryStatus.TIMEOUT)
        except RetryStrategy.TRANSIENT as exc:
            retry_status = RetryStrategy.retry_status(exc)
            if retry_status in RetryStrategy.RETRY_STATUSES:
                retry_after = RetryStrategy.retry_after(response)
                if retry_after is not None:
                    continue
        if response.status_code == 200:
            return _answers(response, questions)
        retry_after = RetryStrategy.retry_after(response)
        if response.status_code not in RetryStrategy.RETRY_STATUSES:
            break
    raise TypeSafeError(f"HTTP {response.status_code}")
