    def settle_all_pending(self, wait: bool = True) -> settlement.Settlement:
        """Settle every ticker's decisions whose holding window has now traded (#1445).

        For a scheduler whose tickers rotate: a ticker it stops analysing would
        otherwise keep its decisions pending, and their lessons out of later runs.
        With ``wait=False`` a pass already running on the same log is not waited for.
        """
        with run_config(self.config):
            return self._settle_all_pending(wait)

    def _settle_all_pending(self, wait: bool) -> settlement.Settlement:
        return self._create_settlement(wait)

    def _create_settlement(self, wait: bool) -> settlement.Settlement:
        return settlement.settle_all_pending(
            self.memory_log, self.reflector, self.config, wait=wait
        )
