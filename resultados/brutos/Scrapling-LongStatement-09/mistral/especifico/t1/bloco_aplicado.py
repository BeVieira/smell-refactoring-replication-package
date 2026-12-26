    def get_counts(self) -> Dict[str, int]:
        counts_dict = {}
        for level in (logging.DEBUG, logging.INFO, logging.WARNING, logging.ERROR, logging.CRITICAL):
            counts_dict[level] = self.counts[level]
        return counts_dict
