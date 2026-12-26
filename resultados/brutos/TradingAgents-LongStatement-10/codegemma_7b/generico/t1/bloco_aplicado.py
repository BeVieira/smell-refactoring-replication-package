    class SettlementHandler:
        def settle_all_pending(self, wait: bool = True) -> settlement.Settlement:
            with run_config(self.config):
                return settlement.settle_all_pending(self.memory_log, self.reflector, self.config, wait=wait)
