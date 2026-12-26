    from typing import Union
    from pathlib import Path

    class AsyncPath:
        def __init__(self, path: Union[str, Path]):
            self.path = Path(path)

        def __truediv__(self, other: str) -> 'AsyncPath':
            return AsyncPath(self.path / other)

    class MyClass:
        CHECKPOINT_FILE = "checkpoint.json"

        def __init__(self, crawldir: Union[str, Path, AsyncPath], interval: float = 300.0):
            self.crawldir = AsyncPath(crawldir)
            self._checkpoint_path = self.crawldir / self.CHECKPOINT_FILE
            self.interval = self._validate_interval(interval)

        def _validate_interval(self, interval: float) -> float:
            if not isinstance(interval, (int, float)):
                raise TypeError("Checkpoints interval must be integer or float.")
            if interval < 0:
                raise ValueError("Checkpoints interval must be equal or greater than 0.")
            return interval
