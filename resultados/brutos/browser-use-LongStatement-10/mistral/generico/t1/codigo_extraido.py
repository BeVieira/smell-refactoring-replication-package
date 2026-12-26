from os import environ, path
from ssl import create_default_context, PROTOCOL_TLS_CLIENT
from truststore import SSLContext
import certifi
import logging

def new_tls_context() -> SSLContext or ssl.SSLContext:
    ctx = truststore_context() or default_context()
    if ctx:
        if custom_ca():
            load_custom_ca(ctx)
        return ctx

def truststore_context() -> SSLContext or None:
    try:
        ctx = SSLContext(PROTOCOL_TLS_CLIENT)
        return ctx if ctx else None
    except Exception:
        logging.debug('truststore unavailable: default TLS context with certifi')

def default_context() -> ssl.SSLContext:
    ctx = create_default_context()
    try:
        ctx.load_verify_locations(certifi.where())
        return ctx
    except Exception:
        logging.debug('certifi unavailable')

def custom_ca() -> bool:
    return bool(environ.get('SSL_CERT_FILE')) or bool(environ.get('SSL_CERT_DIR'))

def load_custom_ca(ctx: SSLContext) -> None:
    cafile, capath = environ.get('SSL_CERT_FILE'), environ.get('SSL_CERT_DIR')
    if cafile or capath:
        try:
            ctx.load_verify_locations(cafile, capath)
        except (OSError, ssl.SSLError) as e:
            logging.debug('SSL_CERT_FILE / SSL_CERT_DIR not loaded: %s', e)
