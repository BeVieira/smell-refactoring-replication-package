    def get_counts(self) -> Dict[str, int]:
        """Return counts as a dictionary with string keys."""
        counts = self.counts
        return {
            "debug": counts[logging.DEBUG],
            "info": counts[logging.INFO],
            "warning": counts[logging.WARNING],
            "error": counts[logging.ERROR],
            "critical": counts[logging.CRITICAL],
        }
