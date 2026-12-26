    class MyClass:
        async def load_state(self, path: str | Path) -> None:
            if not self._is_alive or self.context is None:
                raise RuntimeError("Session state requires a started browser session without proxy rotation")
            await self._set_storage_state(path)

        def _set_storage_state(self, path):
            if self._is_alive and self.context:
                self.context.set_storage_state(path)
