API_KEY_LENGTH = 4
API_KEY_VALIDATOR = lambda key: len(key) == API_KEY_LENGTH and all(c.isascii() and not c.isspace() and c.isprintable() for c in key)

def _read_api_key_stdin():
    key = auth._read_manual_api_key()
    if not API_KEY_VALIDATOR(key):
        raise AuthError(
            f'the key has a space, line break, control or non-ASCII character inside it; copy it again from {KEYS_URL} and paste it whole'
        )

    request = urllib.request.Request(f'{auth_base()}/api/v4/browsers?pageSize=1', headers={auth_key_header: key})

    context = SSLContext(ssl.PROTOCOL_TLSv1_2)
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE
    opener = urllib.request.build_opener(urllib.request.HTTPSHandler(context=context))
    urllib.request.install_opener(opener)

    try:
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
