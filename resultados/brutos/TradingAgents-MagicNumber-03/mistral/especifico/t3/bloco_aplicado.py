_BACKOFF_INITIAL = 1.0
_RETRY_AFTER_MULTIPLIER = 2
_RETRY_AFTER_RANGE = (0.8, 1.2)
_RETRY_AFTER_DEFAULT = None
_RETRY_STATUSES = (200,)

RETRY_AFTER_DEFAULT = None

def calculate_retry_after(response):
    global RETRY_AFTER_DEFAULT
    RETRY_AFTER_DEFAULT = retry_after(response)
    return RETRY_AFTER_DEFAULT

def system_one(state, questions: dict) -> dict[str, dict]:
    BODY = {
        "state": state,
        "model": os.environ.get("TYPESAFE_DEFAULT_MODEL") or _DEFAULT_MODEL,
        "questions": questions,
    }
    HEADERS = {"Authorization": f"Bearer {os.environ.get('TYPESAFE_API_KEY', '')}"}
    backoff = _BACKOFF_INITIAL
    for attempt in range(_ATTEMPTS):
        if attempt:
            time.sleep(backoff * random.uniform(*_RETRY_AFTER_RANGE))
            backoff *= _RETRY_AFTER_MULTIPLIER
        try:
            response = requests.post(_url(), json=BODY, headers=HEADERS, timeout=_TIMEOUT)
        except requests.RequestException as exc:
            failure, retry_after = _get_failure_and_retry_after(exc)
            if isinstance(exc, _TRANSIENT):
                continue
            break
        if response.status_code == 200:
            return _answers(response, questions)
        failure, retry_after = _get_failure_and_retry_after(response)
        if response.status_code not in _RETRY_STATUSES:
            break
    raise TypeSafeError(failure)

def _get_failure_and_retry_after(obj):
    if isinstance(obj, requests.Response):
        return f"HTTP {obj.status_code}", calculate_retry_after(obj)
    return type(obj).__name__, None
