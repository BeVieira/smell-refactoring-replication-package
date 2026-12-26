def new_tls_context() -> ssl.SSLContext:
    def load_certs(path: str) -> None:
        try:
            ctx.load_verify_locations(path)
        except (OSError, ssl.SSLError) as e:
            logger.debug(f'{path} not loaded: {e}')

    ctx = ssl.create_default_context()
    if truststore:
        truststore_ctx = truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        cafile, capath = os.environ.get('SSL_CERT_FILE') or None, os.environ.get('SSL_CERT_DIR') or None
        if cafile or capath:
            load_certs(cafile)
            load_certs(capath)
        ctx = truststore_ctx
    if not certifi:
        logger.debug('certifi unavailable')
    else:
        load_certs(certifi.where())
    return ctx

truststore = import_module('truststore') if os.name == 'nt' else None
certifi = import_module('certifi')
