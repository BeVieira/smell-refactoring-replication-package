    from pathlib import Path, PurePath
    from typing import Union
    import sys
    from types import SimpleNamespace

    class AsyncPath(Path):
        CHECKPOINT_FILE = PurePath('checkpoint.txt')

        def __new__(cls, *args):
            if sys.version_info >= (3, 9):
                return super().__new__(cls, *args)
            else:
                return super().__new__(cls, *args, exist_ok=True)

    class Crawler:
        def __init__(self, crawldir: Union[str, Path, AsyncPath], interval: Union[int, float] = 300.0):
            self.crawldir = AsyncPath(crawldir) if isinstance(crawldir, str) else crawldir
            self._checkpoint_path = self.crawldir / AsyncPath.CHECKPOINT_FILE
            self.interval = interval
            if not isinstance(interval, (int, float)):
                raise TypeError("Checkpoints interval must be integer or float.")
            if interval < 0:
                raise ValueError("Checkpoints interval must be equal or greater than 0.")
