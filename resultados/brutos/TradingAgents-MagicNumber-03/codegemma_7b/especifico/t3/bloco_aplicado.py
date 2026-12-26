_DEFAULT_MODEL = "gpt-3.5-turbo"
_ATTEMPTS = 3
_TIMEOUT = 30
_TRANSIENT = (requests.ConnectionError, requests.Timeout)
_RETRY_STATUSES = (429, 500, 502, 503, 504)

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
    for attempt in range(_ATTEMPTS):
        try:
            response = requests.post(_url(), json=body, headers=headers, timeout=_TIMEOUT)
        except requests.RequestException as exc:
            if isinstance(exc, _TRANSIENT):
                continue
            raise TypeSafeError(f"HTTP {response.status_code}")
        if response.status_code == 200:
            return _answers(response, questions)
        retry_after = _retry_after(response)
        if response.status_code not in _RETRY_STATUSES:
            raise TypeSafeError(f"HTTP {response.status_code}")
        time.sleep(retry_after if retry_after is not None else 1.0)
