    def get_counts(self) -> Dict[str, int]:
        """Return counts as a dictionary with string keys."""
        levels = [logging.DEBUG, logging.INFO, logging.WARNING, logging.ERROR, logging.CRITICAL]
        counts = [self.counts[level] for level in levels]
        return {level.name.lower(): count for level, count in zip(levels, counts)}
