    def _capture_frame(frame_data: Dict[str, Any], duration_ms: int, max_frames: int) -> None:
        elapsed = (monotonic() - started) * 1000
        if elapsed < duration_ms:
            frames[int(elapsed * max_frames / duration_ms)] = frame_data

    def _format_frame_data(frame_data: Dict[str, Any]) -> TextContent | ImageContent:
        timestamp_ms = frame_data["timestamp"]
        viewport_width = frame_data["viewportWidth"]
        viewport_height = frame_data["viewportHeight"]

        return TextContent(
            type="text",
            text=dumps(
                {
                    "timestamp_ms": timestamp_ms,
                    "viewport_width": viewport_width,
                    "viewport_height": viewport_height,
                },
                separators=(",", ":"),
            ),
        ) if isinstance(frame_data["data"], str) else Image(data=frame_data["data"], format="jpeg").to_image_content()

    async def browser_observe(
        self,
        session_id: Annotated[str, Field(description="Browser session ID")],
        duration_ms: Annotated[int, Field(ge=100, le=5000, description="Observation window in milliseconds.")] = 1500,
        max_frames: Annotated[int, Field(ge=2, le=20, description="Maximum number of sampled frames.")] = 12,
    ) -> List[TextContent | ImageContent]:
        started = monotonic()
        frames: Dict[int, Dict[str, Any]] = {}
        try:
            await page.screencast.start(on_frame=_capture_frame, quality=60, size={"width": 800, "height": 800})
            await sleep(max(0, duration_ms / 1000 - (monotonic() - started)))
        except BaseException as error:
            try:
                await _stop_screencast(page)
            except Exception as cleanup_error:
                raise error from cleanup_error
            raise
        await _stop_screencast(page)
        content_list = []
        for frame in frames.values():
            content_list.append(_format_frame_data(frame))
        if not content_list:
            raise RuntimeError("No frames were captured. Try browser_screenshot or a longer observation window.")
        return content_list
