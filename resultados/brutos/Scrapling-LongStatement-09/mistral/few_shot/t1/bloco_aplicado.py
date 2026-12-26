    def get_counts(self) -> Dict[str, int]:
        counts = {
            logging.DEBUG: self.counts[logging.DEBUG],
            logging.INFO: self.counts[logging.INFO],
            logging.WARNING: self.counts[logging.WARNING],
            logging.ERROR: self.counts[logging.ERROR],
            logging.CRITICAL: self.counts[logging.CRITICAL],
        }
        return counts
