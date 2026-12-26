def _read_api_key_stdin() -> str:
    """
    Reads the API key from stdin and validates it.

    Raises:
        auth.AuthError: If the key is invalid or cannot be used.
    """

    key = auth._read_manual_api_key()

    if not key.startswith('bu_'):
        raise auth.AuthError(f'Invalid API key. Keys must start with "bu_".')

    if not key.isascii() or any(c.isspace() or not c.isprintable() for c in key):
        raise auth.AuthError('Invalid API key. Keys cannot contain spaces, line breaks, control characters, or non-ASCII characters.')

    try:
        urlopen_keyed(urllib.request.Request(f'{auth.auth_base()}/api/v4/browsers?pageSize=1', headers={'X-Browser-Use-API-Key': key}), 15).close()
    except urllib.error.HTTPError as e:
        if e.code == 401:
            raise auth.AuthError('Invalid API key.') from None
    except OSError as e:
        reason = getattr(e, 'reason', e)
        if isinstance(reason, ssl.SSLError):
            raise auth.AuthError('Could not connect to the API server. Please check your internet connection.') from None

    return key
