def _close_over_cdp(ws: str) -> bool:
    """CDP Browser.close: Chrome shuts down as when its last window closes, writing cookies and storage to the profile
    first. False when it could not be sent."""
    try:
        from websockets.sync.client import connect

        with connect(ws, open_timeout=3, close_timeout=1, max_size=None) as c:
            close_message = _create_close_message()
            c.send(close_message)
            with contextlib.suppress(Exception):  # Chrome may close the socket before it answers
                c.recv(timeout=3)
        return True
    except Exception as e:  # - fall back to a signal
        logger.debug('Browser.close over CDP failed: %s', e)
        return False

def _create_close_message() -> str:
    return json.dumps({'id': 1, 'method': 'Browser.close'})
