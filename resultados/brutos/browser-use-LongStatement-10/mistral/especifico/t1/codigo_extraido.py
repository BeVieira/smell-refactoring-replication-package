def _get_truststore_context() -> ssl.SSLContext:
    ctx = truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    try:
        ctx.load_verify_locations(os.environ.get('SSL_CERT_FILE'), os.environ.get('SSL_CERT_DIR'))
    except (OSError, ssl.SSLError) as e:
        logger.debug('SSL_CERT_FILE / SSL_CERT_DIR not loaded: %s', e)
    return ctx

def _get_default_context_with_certifi() -> ssl.SSLContext:
    ctx = ssl.create_default_context()
    try:
        ctx.load_verify_locations(certifi.where())
    except Exception as e:
        logger.debug('certifi unavailable: %s', e)
    return ctx

def new_tls_context() -> ssl.SSLContext:
    try:
        import truststore
    except Exception:
        return _get_default_context_with_certifi()

    try:
        import certifi
    except Exception:
        return _get_truststore_context()

    ctx = _get_truststore_context()
    if not ctx:
        ctx = _get_default_context_with_certifi()
    return ctx
