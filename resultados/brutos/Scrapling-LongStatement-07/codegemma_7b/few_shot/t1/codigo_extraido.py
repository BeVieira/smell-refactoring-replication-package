    async def load_state(self, path: str | Path) -> None:
        if not self._is_alive or self.context is None:
            raise RuntimeError("Session state requires a started browser session without proxy rotation")
        await self.context.set_storage_state(path)
