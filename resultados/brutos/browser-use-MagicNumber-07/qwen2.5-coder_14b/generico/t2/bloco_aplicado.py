def _read_api_key_stdin() -> str:
    """The key for `login --api-key-stdin`, checked before anything is stored."""
    import ssl
    import urllib.error
    import urllib.request

    from browser_harness import auth

    from browser_use.auth import KEYS_URL
    from browser_use.utils import urlopen_keyed

    key = auth._read_manual_api_key()  # piped stdin, or a hidden prompt on a terminal; rejects empty and short input
    _validate_api_key_format(key)
    _validate_api_key_characters(key)
    _validate_api_key_with_server(key)
    return key

def _validate_api_key_format(key: str):
    if not key.startswith('bu_'):
        raise auth.AuthError(f'that is not a Browser Use API key (they start with bu_); create one at {KEYS_URL} and paste it')

def _validate_api_key_characters(key: str):
    if not key.isascii() or any(c.isspace() or not c.isprintable() for c in key):
        raise auth.AuthError(
            f'the key has a space, line break, control or non-ASCII character inside it; copy it again from {KEYS_URL} and paste it whole'
        )

def _validate_api_key_with_server(key: str):
    UNAUTHORIZED_STATUS_CODE = 401
    request = urllib.request.Request(f'{auth.auth_base()}/api/v4/browsers?pageSize=1', headers={'X-Browser-Use-API-Key': key})
    try:
        urlopen_keyed(request, 15).close()
    except urllib.error.HTTPError as e:
        if e.code == UNAUTHORIZED_STATUS_CODE:
            raise auth.AuthError(
                f'Browser Use Cloud rejected that key (HTTP {UNAUTHORIZED_STATUS_CODE}); create one at {KEYS_URL} and paste it'
            ) from None
    except OSError as e:
        reason = getattr(e, 'reason', e)
        if isinstance(reason, ssl.SSLError):
            why = getattr(reason, 'verify_message', None) or reason
            raise auth.AuthError(
                f'could not check the key: the TLS connection to {auth.auth_base()} failed ({why}); '
                'the key was not stored. Behind a TLS-inspecting proxy, set SSL_CERT_FILE to its CA bundle and retry'
            ) from None
