    class MyClass:
        CHECKPOINT_FILE = "checkpoint.json"
        DEFAULT_INTERVAL = 300.0

        def __init__(self, crawldir: str | Path | AsyncPath, interval: float = DEFAULT_INTERVAL):
            self.crawldir = AsyncPath(crawldir)
            self._checkpoint_path = self.crawldir / self.CHECKPOINT_FILE
            self.interval = interval
            if not isinstance(interval, (int, float)):
                raise TypeError("Checkpoints interval must be integer or float.")
            else:
                if interval < 0:
                    raise ValueError("Checkpoints interval must be equal or greater than 0.")
