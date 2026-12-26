    def get_counts(self) -> Dict[str, int]:
        """Return counts as a dictionary with string keys."""
        return {
            level.name: count
            for level, count in zip(
                [logging.DEBUG, logging.INFO, logging.WARNING, logging.ERROR, logging.CRITICAL],
                self.counts.values(),
            )
        }
