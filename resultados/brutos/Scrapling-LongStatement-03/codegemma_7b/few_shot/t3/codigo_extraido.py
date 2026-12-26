    async def browser_observe(
        self,
        session_id: Annotated[str, Field(description="Browser session ID")],
        duration_ms: Annotated[int, Field(ge=100, le=5000, description="Observation window in milliseconds.")] = 1500,
        max_frames: Annotated[int, Field(ge=2, le=20, description="Maximum number of sampled frames.")] = 12,
    ) -> List[ImageContent | TextContent]:
        """Inspect browser page motion through a short sequence of timestamped viewport images. The page keeps running during and after capture.
        Use this tool when you get any challenge that require timed actions like games, appearing/disappearing CAPTCHAs, or interacting with any moving elements.
        """

        def capture(frame: Dict[str, Any]) -> None:
            frames[int(elapsed * max_frames / duration_ms)] = frame

        frames: Dict[int, Dict[str, Any]] = {}
        started = monotonic()

        try:
            with self._browser_page(session_id) as (_, page):
                try:
                    await page.screencast.start(on_frame=capture, quality=60, size={"width": 800, "height": 800})
                    await sleep(max(0, duration_ms / 1000 - (monotonic() - started)))
                except BaseException as error:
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
        except Exception as error:
            raise RuntimeError(f"Error during browser observation: {error}") from error

