def system_one(state, questions: dict) -> dict[str, dict]:
    """Ask ``questions`` about ``state``; return the answers keyed by question name.

    Rate-limit and overload responses and dropped connections are retried with
    backoff, honouring ``Retry-After``; any other failure raises
    ``TypeSafeError`` at once.
    """

    def retry_request(attempt):
        if attempt:
            time.sleep(retry_after if retry_after is not None else backoff * random.uniform(0.8, 1.2))
            backoff *= 2
        try:
            response = requests.post(_url(), json=body, headers=headers, timeout=_TIMEOUT)
        except requests.RequestException as exc:
            if isinstance(exc, _TRANSIENT):
                return retry_request(attempt + 1)
            raise TypeSafeError(type(exc).__name__)
        if response.status_code == 200:
            return _answers(response, questions)
        if response.status_code in _RETRY_STATUSES:
            retry_after = _retry_after(response)
            return retry_request(attempt + 1)
        raise TypeSafeError(f"HTTP {response.status_code}")

    body = {
        "state": state,
        "model": os.environ.get("TYPESAFE_DEFAULT_MODEL") or _DEFAULT_MODEL,
        "questions": questions,
    }
    headers = {"Authorization": f"Bearer {os.environ.get('TYPESAFE_API_KEY', '')}"}

    return retry_request(0)
