    from typing import Dict, List, Any, Tuple, Union
    from dataclasses import asdict
    from datetime import timedelta
    from functools import wraps
    import json
    import time
    from aiohttp import web
    from pydantic import BaseModel, Field, validator

    class ImageContent(BaseModel):
        format: str = "jpeg"
        data: bytes

    class TextContent(BaseModel):
        type: str = "text"
        text: str

    class BrowserSession:
        def __init__(self, **kwargs):
            self._aiohttp_session = web.ClientSession(**kwargs)

        async def _browser_page(self, session_id: str) -> Tuple[web.Response, web.HTTPRequest]:
            async with self._aiohttp_session.get(f"http://localhost:{self._port}/session/{session_id}") as resp:
                return resp, self._aiohttp_session.request

        async def _stop_screencast(self, page: web.HTTPRequest):
            await page.screencast.stop()

        async def browser_observe(
            self,
            session_id: str,
            duration_ms: int = 1500,
            max_frames: int = 12,
        ) -> List[Union[ImageContent, TextContent]]:

            class FrameData(BaseModel):
                timestamp_ms: int
                viewport_width: int
                viewport_height: int

            class ScreencastObserver:
                def __init__(self, max_frames: int, duration_ms: int):
                    self.frames: Dict[int, Dict[str, Any]] = {}
                    self.duration_ms = duration_ms
                    self.max_frames = max_frames
                    self.started = time.monotonic()

                def __call__(self, frame: Dict[str, Any]):
                    elapsed = (time.monotonic() - self.started) * 1000
                    if elapsed < self.duration_ms:
                        self.frames[int(elapsed * self.max_frames / self.duration_ms)] = frame

                def __enter__(self):
                    return self

                def __exit__(self, exc_type, exc_val, exc_tb):
                    elapsed = (time.monotonic() - self.started) * 1000
                    if elapsed < self.duration_ms:
                        sleep_time = self.duration_ms - elapsed
                        await asyncio.sleep(sleep_time / 1000)

            @wraps(self.browser_observe)
            async def wrapped_browser_observe(*args, **kwargs):
                observer = ScreencastObserver(*args, **kwargs)
                try:
                    with observer:
                        _, page = await self._browser_page(*args)
                        await page.screencast.start(on_frame=observer, quality=60, size={"width": 800, "height": 800})
                except BaseException as error:
                    try:
                        await self._stop_screencast(page)
                    except Exception as cleanup_error:
                        raise error from cleanup_error
                    raise
                await self._stop_screencast(page)
                if not observer.frames:
                    raise RuntimeError("No frames were captured. Try browser_screenshot or a longer observation window.")
                return [
                    TextContent(**asdict(FrameData(**frame))) if frame["timestamp"] else ImageContent(data=frame["data"], format="jpeg")
                    for frame in sorted(observer.frames.values(), key=lambda x: x["timestamp_ms"])
                ]

            return wrapped_browser_observe(session_id, duration_ms, max_frames)
