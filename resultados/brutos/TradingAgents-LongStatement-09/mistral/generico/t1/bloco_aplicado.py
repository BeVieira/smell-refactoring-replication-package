    class SettlementService:
        def __init__(self, memory_log, reflector, config):
            self.memory_log = memory_log
            self.reflector = reflector
            self.config = config

        def settle_pending(self, company_name):
            with run_config(self.config):
                return settlement.settle_pending(company_name, self.memory_log, self.reflector, self.config)

    class Ticker:
        def settle_pending(self, company_name):
            return SettlementService(self.memory_log, self.reflector, self.config).settle_pending(company_name)
