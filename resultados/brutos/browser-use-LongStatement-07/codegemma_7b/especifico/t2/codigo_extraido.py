def _close_over_cdp(ws: str) -> bool:
	"""CDP Browser.close: Chrome shuts down as when its last window closes, writing cookies and storage to the profile
	first. False when it could not be sent."""
	try:
		from websockets.sync.client import connect

		with connect(ws, open_timeout=3, close_timeout=1, max_size=None) as c:
			_send_close_message(c)
			_wait_for_response(c)
		return True
	except Exception as e:  # - fall back to a signal
		logger.debug('Browser.close over CDP failed: %s', e)
		return False

def _send_close_message(c):
	c.send(json.dumps({'id': 1, 'method': 'Browser.close'}))

def _wait_for_response(c):
	with contextlib.suppress(Exception):  # Chrome may close the socket before it answers
		c.recv(timeout=3)

