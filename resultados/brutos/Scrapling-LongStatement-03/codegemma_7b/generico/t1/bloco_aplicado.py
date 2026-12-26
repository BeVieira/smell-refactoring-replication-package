    from asyncio import sleep
    from json import dumps
    from time import monotonic

    from playwright.async_api import Page

    class BrowserObserver:
        async def browser_observe(
            self,
            session_id: str,
            duration_ms: int = 1500,
            max_frames: int = 12,
        ) -> list[ImageContent | TextContent]:
            """Inspect browser page motion through a short sequence of timestamped viewport images. The page keeps running during and after capture.
            Use this tool when you get any challenge that require timed actions like games, appearing/disappearing CAPTCHAs, or interacting with any moving elements.
            """
            async with self._browser_page(session_id) as (_, page):
                frames: dict[int, dict[str, any]] = {}
                started = monotonic()

                async def capture(frame: dict[str, any]) -> None:
                    elapsed = (monotonic() - started) * 1000
                    if elapsed < duration_ms:
                        frames[int(elapsed * max_frames / duration_ms)] = frame

                try:
                    await page.screencast.start(on_frame=capture, quality=60, size={"width": 800, "height": 800})
                    await sleep(max(0, duration_ms / 1000 - (monotonic() - started)))
                except Exception as error:
                    try:
                        await _stop_screencast(page)
                    except Exception as cleanup_error:
                        raise error from cleanup_error
                    raise
                await _stop_screencast(page)
                if not frames:
                    raise RuntimeError("No frames were captured. Try browser_screenshot or a longer observation window.")
                return [
                    content
                    for frame in frames.values()
                    for content in (
                        TextContent(
                            type="text",
                            text=dumps(
                                {
                                    "timestamp_ms": frame["timestamp"],
                                    "viewport_width": frame["viewportWidth"],
                                    "viewport_height": frame["viewportHeight"],
                                },
                                separators=(",", ":"),
                            ),
                        ),
                        Image(data=frame["data"], format="jpeg").to_image_content(),
                    )
                ]
