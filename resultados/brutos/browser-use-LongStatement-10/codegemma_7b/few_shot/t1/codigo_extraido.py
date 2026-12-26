def new_tls_context() -> ssl.SSLContext:
	"""The TLS context of every HTTPS request this package makes itself."""
	try:
		import truststore

		ctx = truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
		cafile, capath = os.environ.get('SSL_CERT_FILE') or None, os.environ.get('SSL_CERT_DIR') or None
		if cafile or capath:
			try:
				ctx.load_verify_locations(cafile, capath)
			except (OSError, ssl.SSLError):
				pass
		return ctx
	except Exception:
		pass
	try:
		import certifi

		ctx.load_verify_locations(certifi.where())
	except Exception:
		pass
	return ssl.create_default_context()
