    def settle_pending(self, company_name) -> settlement.Settlement:
        """Settle this ticker's decisions whose holding window has now traded.

        A run settles every due decision alongside its analysts, so its own
        decision stays pending until a later run. A caller that is done
        analyzing a ticker (a backtest sweep, a scheduled job) calls this to
        settle it now. Returns what was settled and what failed.
        """
        with run_config(self.config):
            return self._settle_pending_with_config(company_name)

    def _settle_pending_with_config(self, company_name):
        return self._settle_pending_internal(company_name, self.memory_log, self.reflector, self.config)

    def _settle_pending_internal(self, company_name, memory_log, reflector, config):
        return settlement.settle_pending(company_name, memory_log, reflector, config)
