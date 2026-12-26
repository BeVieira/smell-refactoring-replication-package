    def get_counts(self) -> Dict[str, int]:
        """Return counts as a dictionary with string keys."""
        counts = [self.counts[level] for level in [logging.DEBUG, logging.INFO, logging.WARNING, logging.ERROR, logging.CRITICAL]]
        return {
            level.name.lower(): count
            for level, count in zip(
                [logging.DEBUG, logging.INFO, logging.WARNING, logging.ERROR, logging.CRITICAL],
                counts,
            )
        }
