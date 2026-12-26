    class SettlementProcessor:
        def __init__(self, config, memory_log, reflector):
            self.config = config
            self.memory_log = memory_log
            self.reflector = reflector

        def settle_pending(self, company_name) -> settlement.Settlement:
            """Settle this ticker's decisions whose holding window has now traded.

            A run settles every due decision alongside its analysts, so its own
            decision stays pending until a later run. A caller that is done
            analyzing a ticker (a backtest sweep, a scheduled job) calls this to
            settle it now. Returns what was settled and what failed.
            """
            with run_config(self.config):
                return settlement.settle_pending(company_name, self.memory_log, self.reflector, self.config)
