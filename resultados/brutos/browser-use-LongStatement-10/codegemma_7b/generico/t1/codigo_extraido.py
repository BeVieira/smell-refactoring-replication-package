import os
import ssl

try:
    import truststore

    def new_tls_context() -> ssl.SSLContext:
        ctx = truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        cafile, capath = os.environ.get('SSL_CERT_FILE') or None, os.environ.get('SSL_CERT_DIR') or None
        if cafile or capath:
            try:
                ctx.load_verify_locations(cafile, capath)
            except (OSError, ssl.SSLError):
                pass
        return ctx

except Exception:
    import certifi

    def new_tls_context() -> ssl.SSLContext:
        ctx = ssl.create_default_context()
        try:
            ctx.load_verify_locations(certifi.where())
        except Exception:
            pass
        return ctx
