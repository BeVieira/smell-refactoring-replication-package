from websockets.sync.client import connect
import contextlib
import json

def _close_over_cdp(ws: str) -> bool:
    try:
        with connect(ws, open_timeout=3, close_timeout=1, max_size=None) as c:
            c.send(json.dumps({'id': 1, 'method': 'Browser.close'}))
            with contextlib.suppress(Exception):
                c.recv(timeout=3)
        return True
    except Exception:
        return False
