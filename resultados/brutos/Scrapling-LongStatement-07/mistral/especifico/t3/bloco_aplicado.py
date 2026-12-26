    async def _load_state_helper(path: str | Path) -> None:
        """Helper function to load state from a Playwright-compatible JSON file."""
        if not self._is_alive or self.context is None:
            raise RuntimeError("Session state requires a started browser session without proxy rotation")

        await self.context.storage_state.restore(path, from_disk=True, merge_storage_state=False)

    async def load_state(self, path: str | Path) -> None:
        """Replace cookies, local storage and IndexedDB from a Playwright-compatible JSON file.

        Requires a started session without proxy rotation. Fetch or reload pages to use the restored login.
        """
        await _load_state_helper(path)
        await self.context.page.reload()
