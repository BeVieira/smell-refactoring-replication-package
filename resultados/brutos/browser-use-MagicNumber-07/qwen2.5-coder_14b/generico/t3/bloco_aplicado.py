def _validate_api_key_with_server(key: str):
    def is_unauthorized_status_code(status_code: int) -> bool:
        return status_code == 401

    request = urllib.request.Request(f'{auth.auth_base()}/api/v4/browsers?pageSize=1', headers={'X-Browser-Use-API-Key': key})
    try:
        urlopen_keyed(request, 15).close()
    except urllib.error.HTTPError as e:
        if is_unauthorized_status_code(e.code):
            raise auth.AuthError(
                f'Browser Use Cloud rejected that key (HTTP {e.code}); create one at {KEYS_URL} and paste it'
            ) from None
    except OSError as e:
        reason = getattr(e, 'reason', e)
        if isinstance(reason, ssl.SSLError):
            why = getattr(reason, 'verify_message', None) or reason
            raise auth.AuthError(
                f'could not check the key: the TLS connection to {auth.auth_base()} failed ({why}); '
                'the key was not stored. Behind a TLS-inspecting proxy, set SSL_CERT_FILE to its CA bundle and retry'
            ) from None
