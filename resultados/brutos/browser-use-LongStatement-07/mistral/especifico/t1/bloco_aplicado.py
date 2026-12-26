def _close_over_cdp(ws: str) -> bool:
    from websockets.sync.client import connect

    def _send_and_recv(c, timeout):
        c.send(json.dumps({'id': 1, 'method': 'Browser.close'}))
        try:
            c.recv(timeout=timeout)
            return True
        except Exception:
            return False

    try:
        with connect(ws, open_timeout=3, close_timeout=1, max_size=None) as c:
            if not _send_and_recv(c, 3):
                return False
    except Exception as e:
        logger.debug('Browser.close over CDP failed: %s', e)
        return False

    return True
