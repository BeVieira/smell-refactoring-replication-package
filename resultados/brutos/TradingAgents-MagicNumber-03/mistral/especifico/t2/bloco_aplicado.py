_BACKOFF_INITIAL = 1.0
_RETRY_AFTER_MULTIPLIER = 2
_RETRY_AFTER_RANGE = (0.8, 1.2)
_RETRY_AFTER_DEFAULT = None
_RETRY_STATUSES = (200,)

def _calculate_retry_after(response):
    global _RETRY_AFTER_DEFAULT
    _RETRY_AFTER_DEFAULT = _retry_after(response)
    return _RETRY_AFTER_DEFAULT

def system_one(state, questions: dict) -> dict[str, dict]:
    """Ask ``questions`` about ``state``; return the answers keyed by question name.

    Rate-limit and overload responses and dropped connections are retried with
    backoff, honouring ``Retry-After``; any other failure raises
    ``TypeSafeError`` at once.
    """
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
            failure, retry_after = type(exc).__name__, None
            if isinstance(exc, _TRANSIENT):
                continue
            break
        if response.status_code == 200:
            return _answers(response, questions)
        failure, retry_after = f"HTTP {response.status_code}", _calculate_retry_after(response)
        if response.status_code not in _RETRY_STATUSES:
            break
    raise TypeSafeError(failure)
