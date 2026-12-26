import json
import time
import websockets
import asyncio
import logging

async def _close_over_cdp(ws):
    try:
        async with websockets.connect(ws, open_timeout=3, close_timeout=1, max_size=None) as c:
            await c.send(json.dumps({'id': 1, 'method': 'Browser.close'}))
            try:
                await c.recv()
            except websockets.exceptions.ConnectionClosedError:
                pass
            else:
                await asyncio.sleep(3)  # Allow some time for the response

            return True
    except Exception as e:
        logging.debug('Browser.close over CDP failed: %s', e)
        return False
