def _read_api_key_stdin() -> str:
    """
    Reads the API key from stdin and validates it.

    Raises:
        auth.AuthError: If the key is invalid or cannot be used.
    """

    key = auth._read_manual_api_key()

    if not _is_valid_key(key):
        raise auth.AuthError('Invalid API key.')

    try:
        urlopen_keyed(urllib.request.Request(f'{auth.auth_base()}/api/v4/browsers?pageSize=1', headers={'X-Browser-Use-API-Key': key}), 401).close()
    except urllib.error.HTTPError as e:
        if e.code == 401:
            raise auth.AuthError('Invalid API key.') from None
    except OSError as e:
        reason = getattr(e, 'reason', e)
        if isinstance(reason, ssl.SSLError):
            raise auth.AuthError('Could not connect to the API server. Please check your internet connection.') from None

    return key

def _is_valid_key(key: str) -> bool:
    if not key.startswith('bu_'):
        return False

    if not key.isascii() or any(c.isspace() or not c.isprintable() for c in key):
        return False

    return True
