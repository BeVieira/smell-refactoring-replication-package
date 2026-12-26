def system_one(state, questions: dict) -> dict[str, dict]:
    """Ask ``questions`` about ``state``; return the answers keyed by question name.

    Rate-limit and overload responses and dropped connections are retried with
    backoff, honouring ``Retry-After``; any other failure raises
    ``TypeSafeError`` at once.
    """

    def _request():
        body = {
            "state": state,
            "model": os.environ.get("TYPESAFE_DEFAULT_MODEL") or _DEFAULT_MODEL,
            "questions": questions,
        }
        headers = {"Authorization": f"Bearer {os.environ.get('TYPESAFE_API_KEY', '')}"}
        return requests.post(_url(), json=body, headers=headers, timeout=_TIMEOUT)

    def _handle_response(response):
        if response.status_code == 200:
            return _answers(response, questions)
        raise TypeSafeError(f"HTTP {response.status_code}")

    def _retry_with_backoff(attempt):
        if attempt >= _ATTEMPTS:
            raise TypeSafeError("Maximum retries reached.")
        time.sleep(retry_after if retry_after is not None else backoff * random.uniform(0.8, 1.2))
        backoff *= 2
        return _request()

    for attempt in range(_ATTEMPTS):
        try:
            response = _retry_with_backoff(attempt)
        except requests.RequestException as exc:
            failure, retry_after = type(exc).__name__, None
            if isinstance(exc, _TRANSIENT):
                continue
            raise
        _handle_response(response)
