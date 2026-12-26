    from pathlib import Path

    class CheckpointManager:
        CHECKPOINT_FILE = "checkpoint.json"

        def __init__(self, crawldir: str | Path, interval: float = 300.0):
            self.crawldir = Path(crawldir)
            self._checkpoint_path = self.crawldir / self.CHECKPOINT_FILE
            self.interval = interval

            if not isinstance(interval, (int, float)):
                raise TypeError("Checkpoints interval must be integer or float.")
            if interval < 0:
                raise ValueError("Checkpoints interval must be equal or greater than 0.")
