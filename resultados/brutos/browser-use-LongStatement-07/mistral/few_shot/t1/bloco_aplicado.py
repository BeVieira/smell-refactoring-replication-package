def _close_over_cdp(ws: str) -> bool:
    from websockets.sync.client import connect

    def send_and_recv(c):
        c.send(json.dumps({'id': 1, 'method': 'Browser.close'}))
        try:
            return c.recv(timeout=3)
        except Exception:
            pass

    with connect(ws, open_timeout=3, close_timeout=1, max_size=None) as c:
        response = send_and_recv(c)
    return bool(response)
