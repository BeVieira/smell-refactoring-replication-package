import ssl
import os
import logging

logger = logging.getLogger(__name__)

def new_tls_context() -> ssl.SSLContext:
    """The TLS context of every HTTPS request this package makes itself: it trusts what the OS trusts. Python's default
    context reads only the roots already in the Windows store, and a fresh Windows host fetches a missing root (the
    Starfield root behind api.browser-use.com) only when the OS verifier asks for it: urllib failed with
    CERTIFICATE_VERIFY_FAILED where Edge, curl.exe and the model calls (httpx2 uses truststore) worked. truststore verifies
    with the OS (Windows CryptoAPI, macOS Security, OpenSSL's system store on Linux); SSL_CERT_FILE and SSL_CERT_DIR are
    trusted too, as before. Without truststore: Python's default context plus certifi's roots."""
    try:
        import truststore

        ctx = truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        _load_custom_ca(ctx)
        return ctx
    except Exception as e:  # - not installed, or this platform's verifier cannot load
        logger.debug('truststore unavailable (%s): default TLS context with certifi', e)

    ctx = ssl.create_default_context()
    _load_certifi(ctx)
    return ctx

def _load_custom_ca(ctx: ssl.SSLContext):
    cafile, capath = os.environ.get('SSL_CERT_FILE'), os.environ.get('SSL_CERT_DIR')
    if cafile or capath:
        try:
            ctx.load_verify_locations(cafile, capath)
        except (OSError, ssl.SSLError) as e:
            logger.debug('SSL_CERT_FILE / SSL_CERT_DIR not loaded: %s', e)

def _load_certifi(ctx: ssl.SSLContext):
    try:
        import certifi

        ctx.load_verify_locations(certifi.where())
    except Exception as e:  # - certifi missing or unreadable: the default roots alone
        logger.debug('certifi unavailable: %s', e)
