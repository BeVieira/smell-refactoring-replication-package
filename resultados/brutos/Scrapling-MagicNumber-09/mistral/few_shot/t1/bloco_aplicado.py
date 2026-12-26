    CHECKPOINT_FILE = "checkpoint.txt"
    MIN_INTERVAL = 0.0

    class Checkpointer:
        def __init__(self, crawldir: str | Path | AsyncPath, interval: float = MIN_INTERVAL):
            self.crawldir = AsyncPath(crawldir)
            self._checkpoint_path = self.crawldir / CHECKPOINT_FILE
            self.interval = interval
            if not isinstance(self.interval, (int, float)):
                raise TypeError(f"Checkpoints interval must be integer or float. Got type: {type(self.interval)}")
            if self.interval < MIN_INTERVAL:
                raise ValueError("Checkpoints interval must be equal or greater than 0.")
