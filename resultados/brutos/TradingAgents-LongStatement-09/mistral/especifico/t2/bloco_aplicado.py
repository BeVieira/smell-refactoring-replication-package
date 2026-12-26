    def settle_pending(self, company_name) -> settlement.Settlement:
        with run_config(self.config) as run_config:
            return settlement.settle_pending(
                company_name, self.memory_log, self.reflector, run_config
            )
