    CHECKPOINT_INTERVAL_DEFAULT = 300.0


    class CheckpointManager:
        def __init__(self, crawldir: str | Path | AsyncPath, interval: float = CHECKPOINT_INTERVAL_DEFAULT):
            self.crawldir = AsyncPath(crawldir)
            self._checkpoint_path = self.crawldir / self.CHECKPOINT_FILE
            self.interval = interval
            if not isinstance(interval, (int, float)):
                raise TypeError("Checkpoints interval must be integer or float.")
            else:
                if interval < 0:
                    raise ValueError("Checkpoints interval must be equal or greater than 0.")
