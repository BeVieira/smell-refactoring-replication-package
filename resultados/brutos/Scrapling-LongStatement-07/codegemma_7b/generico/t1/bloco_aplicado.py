    from pathlib import Path

    class BrowserStateLoader:
        async def load_state(self, path: str | Path) -> None:
            """Loads browser state from a Playwright-compatible JSON file.

            Requires a started session without proxy rotation. Fetch or reload pages to use the restored login.
            """
            if not self._is_alive or self.context is None:
                raise RuntimeError("Session state requires a started browser session without proxy rotation")
            await self.context.set_storage_state(path)
