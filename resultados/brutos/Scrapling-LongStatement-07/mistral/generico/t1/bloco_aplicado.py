    from pathlib import Path
    from typing import Union
    import asyncio

    class Session:
        def __init__(self):
            self._is_alive = True
            self.context = None

        async def ensure_context(self):
            if not self._is_alive or self.context is None:
                raise RuntimeError("Session state requires a started browser session without proxy rotation")

        async def load_state(self, path: Union[str, Path]) -> None:
            await self.ensure_context()
            path = Path(path) if isinstance(path, str) else path
            await self.context.set_storage_state(path)
