    def get_counts(self) -> Dict[str, int]:
        """Return counts as a dictionary with string keys."""
        counts = self.counts.values()
        levels = [logging.DEBUG, logging.INFO, logging.WARNING, logging.ERROR, logging.CRITICAL]
        return {level.name: count for level, count in zip(levels, counts)}
