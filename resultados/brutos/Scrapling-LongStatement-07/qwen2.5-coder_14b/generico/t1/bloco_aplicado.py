    from pathlib import Path

    class BrowserSession:
        def __init__(self, is_alive: bool, context: 'Context' | None):
            self._is_alive = is_alive
            self.context = context

        async def load_state(self, path: str | Path) -> None:
            """Replace cookies, local storage and IndexedDB from a Playwright-compatible JSON file.

            Requires a started session without proxy rotation. Fetch or reload pages to use the restored login.
            """
            if not self._is_alive or self.context is None:
                raise RuntimeError("Session state requires a started browser session without proxy rotation")
            await self.context.set_storage_state(path)
