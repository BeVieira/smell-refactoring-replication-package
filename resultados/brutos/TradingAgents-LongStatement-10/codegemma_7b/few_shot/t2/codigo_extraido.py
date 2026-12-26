    def settle_all_pending(self, wait: bool = True) -> settlement.Settlement:
        """Settle every ticker's decisions whose holding window has now traded (#1445).

        For a scheduler whose tickers rotate: a ticker it stops analysing would
        otherwise keep its decisions pending, and their lessons out of later runs.
        With ``wait=False`` a pass already running on the same log is not waited for.
        """

        def settle_pending(memory_log, reflector, config, wait):
            return settlement.settle_all_pending(memory_log, reflector, config, wait=wait)

        with run_config(self.config):
            return settle_pending(self.memory_log, self.reflector, self.config, wait=wait)

