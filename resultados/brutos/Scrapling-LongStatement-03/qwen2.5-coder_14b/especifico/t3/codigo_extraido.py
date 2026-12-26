    async def browser_observe(
        self,
        session_id: Annotated[str, Field(description="Browser session ID")],
        duration_ms: Annotated[int, Field(ge=100, le=5000, description="Observation window in milliseconds.")] = 1500,
        max_frames: Annotated[int, Field(ge=2, le=20, description="Maximum number of sampled frames.")] = 12,
    ) -> List[ImageContent | TextContent]:
        """Inspect browser page motion through a short sequence of timestamped viewport images. The page keeps running during and after capture.
        Use this tool when you get any challenge that require timed actions like games, appearing/disappearing CAPTCHAs, or interacting with any moving elements.
        """
        with self._browser_page(session_id) as (_, page):
            frames: Dict[int, Dict[str, Any]] = {}
            started = monotonic()

            def capture(frame: Dict[str, Any]) -> None:
                elapsed = (monotonic() - started) * 1000
                if elapsed < duration_ms:
                    frames[int(elapsed * max_frames / duration_ms)] = frame

            try:
                await page.screencast.start(on_frame=capture, quality=60, size={"width": 800, "height": 800})
                await sleep(max(0, duration_ms / 1000 - (monotonic() - started)))
            except BaseException as error:
                await self._stop_screencast(page)
                raise error
            await self._stop_screencast(page)
            if not frames:
                raise RuntimeError("No frames were captured. Try browser_screenshot or a longer observation window.")
            return self._process_frames(frames)

    async def _stop_screencast(self, page: Any) -> None:
        try:
            await page.screencast.stop()
        except Exception as cleanup_error:
            raise cleanup_error

    def _process_frames(self, frames: Dict[int, Dict[str, Any]]) -> List[ImageContent | TextContent]:
        return [
            content
            for frame in frames.values()
            for content in (
                self._create_text_content(frame),
                self._create_image_content(frame),
            )
        ]

    def _create_text_content(self, frame: Dict[str, Any]) -> TextContent:
        frame_data = {
            "timestamp_ms": frame["timestamp"],
            "viewport_width": frame["viewportWidth"],
            "viewport_height": frame["viewportHeight"],
        }
        return TextContent(
            type="text",
            text=dumps(frame_data, separators=(",", ":")),
        )

    def _create_image_content(self, frame: Dict[str, Any]) -> ImageContent:
        return Image(data=frame["data"], format="jpeg").to_image_content()
