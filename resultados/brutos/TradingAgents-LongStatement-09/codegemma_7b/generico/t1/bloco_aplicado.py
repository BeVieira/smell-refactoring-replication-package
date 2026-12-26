    class SettlementHandler:
        def settle_pending(self, company_name) -> settlement.Settlement:
            with run_config(self.config):
                return settlement.settle_pending(company_name, self.memory_log, self.reflector, self.config)
