    class SettlementManager:
        def __init__(self, memory_log, reflector, config):
            self.memory_log = memory_log
            self.reflector = reflector
            self.config = config

        def settle_all_pending(self, wait=True):
            with run_config(self.config):
                return settlement.settle_all_pending(self.memory_log, self.reflector, self.config, wait=wait)

        def settle_pending(self, ticker):
            return settlement.settle_pending(self.memory_log, self.reflector, self.config, ticker)

        def stop_analyzing(self, ticker):
            self.reflector.stop_analyzing(ticker)

    class Scheduler:
        def __init__(self):
            self.settlement_manager = SettlementManager(self.memory_log, self.reflector, self.config)

        def settle_all_pending(self, wait=True):
            return self.settlement_manager.settle_all_pending(wait)

        def settle_pending(self, ticker):
            self.settlement_manager.stop_analyzing(ticker)
            return self.settlement_manager.settle_pending(ticker)
