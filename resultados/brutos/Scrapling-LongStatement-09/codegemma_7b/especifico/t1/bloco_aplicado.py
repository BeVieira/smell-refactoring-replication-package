    def get_counts(self) -> Dict[str, int]:
        """Return counts as a dictionary with string keys."""
        counts = {
            logging.DEBUG: self.counts[logging.DEBUG],
            logging.INFO: self.counts[logging.INFO],
            logging.WARNING: self.counts[logging.WARNING],
            logging.ERROR: self.counts[logging.ERROR],
            logging.CRITICAL: self.counts[logging.CRITICAL],
        }
        return {level.name: count for level, count in counts.items()}
