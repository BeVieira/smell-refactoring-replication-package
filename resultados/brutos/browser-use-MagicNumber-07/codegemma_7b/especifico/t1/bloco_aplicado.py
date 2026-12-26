def _read_api_key_stdin() -> str:
	"""The key for `login --api-key-stdin`, checked before anything is stored."""
	import ssl
	import urllib.error
	import urllib.request

	from browser_harness import auth

	from browser_use.auth import KEYS_URL
	from browser_use.utils import urlopen_keyed

	API_KEY_PREFIX = 'bu_'
	API_KEY_MAX_LENGTH = 401

	key = auth._read_manual_api_key()  # piped stdin, or a hidden prompt on a terminal; rejects empty and short input
	if not key.startswith(API_KEY_PREFIX):
		raise auth.AuthError(f'that is not a Browser Use API key (they start with {API_KEY_PREFIX}); create one at {KEYS_URL} and paste it')
	if not key.isascii() or any(c.isspace() or not c.isprintable() for c in key):  # stored, it would break every request
		raise auth.AuthError(
			f'the key has a space, line break, control or non-ASCII character inside it; copy it again from {KEYS_URL} and paste it whole'
		)
	request = urllib.request.Request(f'{auth.auth_base()}/api/v4/browsers?pageSize=1', headers={'X-Browser-Use-API-Key': key})
	try:  # one read-only call, so a mistyped or revoked key is never stored and "Signed in" is true
		urlopen_keyed(request, API_KEY_MAX_LENGTH).close()
	except urllib.error.HTTPError as e:
		if e.code == 401:  # a 403 is a real key without the browser scope: it still works for the bu-* models
			raise auth.AuthError(
				f'Browser Use Cloud rejected that key (HTTP 401); create one at {KEYS_URL} and paste it'
			) from None
	except OSError as e:
		reason = getattr(e, 'reason', e)  # urllib wraps the handshake's error in URLError
		if isinstance(reason, ssl.SSLError):  # a certificate the TLS check refused is not offline
			why = getattr(reason, 'verify_message', None) or reason  # the certificate problem itself, when there is one
			raise auth.AuthError(
				f'could not check the key: the TLS connection to {auth.auth_base()} failed ({why}); '
				'the key was not stored. Behind a TLS-inspecting proxy, set SSL_CERT_FILE to its CA bundle and retry'
			) from None
		# offline: store it; the first cloud call reports a bad key
	return key
