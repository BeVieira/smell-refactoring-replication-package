API_KEY_MIN_LENGTH = 4
API_KEY_BASE_URL = 'https://browser-use.com/api/keys'
API_KEY_VALIDATION_URL = 'https://browser-use.com/api/v4/browsers?pageSize=1'
API_KEY_ERROR_MESSAGE_TEMPLATE = '{}: create one at {} and paste it'

def _validate_api_key(key: str) -> None:
    if not key.startswith('bu_'):
        raise auth.AuthError(API_KEY_ERROR_MESSAGE_TEMPLATE.format('that is not a Browser Use API key (they start with bu_);', API_KEY_BASE_URL))
    if len(key) < API_KEY_MIN_LENGTH:
        raise auth.AuthError(API_KEY_ERROR_MESSAGE_TEMPLATE.format('the key has less than {} characters;'.format(API_KEY_MIN_LENGTH), API_KEY_BASE_URL))
    if not key.isascii() or any(c.isspace() or not c.isprintable() for c in key):
        raise auth.AuthError(API_KEY_ERROR_MESSAGE_TEMPLATE.format('the key has a space, line break, control or non-ASCII character inside it;', API_KEY_BASE_URL))

def _read_api_key_stdin() -> str:
    import ssl
    import urllib.error
    import urllib.request

    from browser_harness import auth

    from browser_use.auth import KEYS_URL
    from browser_use.utils import urlopen_keyed

    key = auth._read_manual_api_key()
    _validate_api_key(key)

    request = urllib.request.Request(API_KEY_VALIDATION_URL, headers={'X-Browser-Use-API-Key': key})
    try:
        response = urlopen_keyed(request, 15)
        response.close()
    except (urllib.error.HTTPError, OSError) as e:
        error_message = API_KEY_ERROR_MESSAGE_TEMPLATE.format('Browser Use Cloud rejected that key (HTTP {} or {}).'.format(e.code, e.reason), API_KEY_BASE_URL)
        if isinstance(e, ssl.SSLError):
            why = getattr(e, 'verify_message', None) or e
            error_message += ' the TLS connection to {} failed ({}); ' \
                             'the key was not stored. Behind a TLS-inspecting proxy, set SSL_CERT_FILE to its CA bundle and retry'.format(auth.auth_base(), why)
        raise auth.AuthError(error_message) from None

    return key
