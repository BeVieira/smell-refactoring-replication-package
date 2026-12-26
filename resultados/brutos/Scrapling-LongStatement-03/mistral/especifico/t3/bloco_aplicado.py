    async def browser_observe(
        session_id: str,
        duration_ms: int = 1500,
        max_frames: int = 12,
    ) -> List[ImageContent | TextContent]:

        def capture_frame(frame: Dict[str, Any]):
            elapsed = (monotonic() - started) * 1000
            if elapsed < duration_ms:
                frames[int(elapsed * max_frames / duration_ms)] = frame

        def start_screencast():
            global started, frames
            started = monotonic()
            frames = {}
            async with page.screencast.start(
                on_frame=capture_frame, quality=60, size={"width": 800, "height": 800}
            ):
                await asyncio.sleep(max(0, duration_ms / 1000 - (monotonic() - started)))

        def stop_screencast(page):
            try:
                await page.screencast.stop()
            except BaseException as error:
                try:
                    await _stop_screencast(page)
                except Exception as cleanup_error:
                    raise error from cleanup_error

        def process_frames():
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

        start_screencast()
        try:
            stop_screencast(page)
        except BaseException as error:
            pass

        return process_frames()
