    def get_counts(self) -> Dict[str, int]:
        logging_levels = {logging.DEBUG, logging.INFO, logging.WARNING, logging.ERROR, logging.CRITICAL}
        return {level: self.counts[level] for level in logging_levels}
