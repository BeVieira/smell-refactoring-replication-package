    async def load_state(self, path: str | Path) -> None:
        """Replace cookies, local storage and IndexedDB from a Playwright-compatible JSON file.

        Requires a started session without proxy rotation. Fetch or reload pages to use the restored login.
        """
        if not self._is_alive or self.context is None:
            raise RuntimeError("Session state requires a started browser session without proxy rotation")

        await self._set_storage_state(path)

    async def _set_storage_state(self, path: str | Path) -> None:
        if self.context is not None:
            try:
                await self.context.set_storage_state(path)
            except Exception as e:
                raise RuntimeError("Failed to set storage state: {}".format(e)) from e
