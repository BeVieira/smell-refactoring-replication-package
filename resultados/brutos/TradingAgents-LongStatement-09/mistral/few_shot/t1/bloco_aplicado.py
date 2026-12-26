    def settle_pending(self, company_name) -> settlement.Settlement:
        config = self.config
        memory_log = self.memory_log
        reflector = self.reflector

        with run_config(config):
            return settlement.settle_pending(company_name, memory_log, reflector, config)
