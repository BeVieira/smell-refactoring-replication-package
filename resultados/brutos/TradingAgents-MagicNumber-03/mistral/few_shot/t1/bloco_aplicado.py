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

def system_one(state, questions: dict) -> dict[str, dict]:
    body = {
        "state": state,
        "model": os.environ.get("TYPESAFE_DEFAULT_MODEL") or _DEFAULT_MODEL,
        "questions": questions,
    }
    headers = {"Authorization": f"Bearer {os.environ.get('TYPESAFE_API_KEY', '')}"}
    backoff, retry_after = _RETRY_BACKOFF, None
    for attempt in range(_RETRY_MAX_ATTEMPTS):
        if attempt:
            time.sleep(retry_after if retry_after is not None else backoff * random.uniform(_RETRY_SLEEP_FACTOR, _RETRY_SLEEP_MULTIPLIER))
            backoff *= 2
        try:
            response = requests.post(_url(), json=body, headers=headers, timeout=_TIMEOUT)
        except _TRANSIENT as exc:
            if isinstance(exc, requests.HTTPError) and response.status_code in [429, 503]:
                retry_after = _RETRY_AFTER_429 if response.status_code == 429 else _RETRY_AFTER_503
                continue
            break
        if response.status_code == 200:
            return _answers(response, questions)
        retry_after = _retry_after(response)
        if response.status_code not in _RETRY_STATUSES:
            break
    raise TypeSafeError(f"HTTP {response.status_code}")
