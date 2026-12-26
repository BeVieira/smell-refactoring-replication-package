from urllib.error import HTTPError, URLError
from ssl import SSLError, SSLContext
import ssl
import urllib.request
from browser_harness.auth import AuthError, auth_base, auth_key_header
from browser_use.auth import KEYS_URL
from browser_use.utils import urlopen_keyed

def _read_api_key_stdin() -> str:
    key = auth._read_manual_api_key()
    if not key.startswith('bu_'):
        raise AuthError(f'that is not a Browser Use API key (they start with bu_); create one at {KEYS_URL} and paste it')

    def is_valid_key(key: str) -> bool:
        return all(c.isascii() and not c.isspace() and c.isprintable() for c in key)

    if not is_valid_key(key):
        raise AuthError(
            f'the key has a space, line break, control or non-ASCII character inside it; copy it again from {KEYS_URL} and paste it whole'
        )

    request = urllib.request.Request(f'{auth_base()}/api/v4/browsers?pageSize=1', headers={auth_key_header: key})

    try:
        context = SSLContext(ssl.PROTOCOL_TLSv1_2)
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE
        opener = urllib.request.build_opener(urllib.request.HTTPSHandler(context=context))
        urllib.request.install_opener(opener)
        response = urlopen_keyed(request, 15)
        response.close()
    except (HTTPError, URLError, SSLError) as e:
        if e.code == 401:
            raise AuthError(
                f'Browser Use Cloud rejected that key (HTTP 401); create one at {KEYS_URL} and paste it'
            ) from None
        reason = getattr(e, 'reason', e)
        if isinstance(reason, ssl.SSLError):
            why = getattr(reason, 'verify_message', None) or reason
            raise AuthError(
                f'could not check the key: the TLS connection to {auth_base()} failed ({why}); '
                'the key was not stored. Behind a TLS-inspecting proxy, set SSL_CERT_FILE to its CA bundle and retry'
            ) from None
    return key
