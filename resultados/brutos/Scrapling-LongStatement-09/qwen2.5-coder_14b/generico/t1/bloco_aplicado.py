    def get_counts(self) -> Dict[str, int]:
        """Return counts as a dictionary with string keys."""
        log_levels = {
            "debug": logging.DEBUG,
            "info": logging.INFO,
            "warning": logging.WARNING,
            "error": logging.ERROR,
            "critical": logging.CRITICAL,
        }
        return {level: self.counts[level_value] for level, level_value in log_levels.items()}
