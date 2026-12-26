    def settle_all_pending(self, wait: bool = True) -> settlement.Settlement:
        local_config = self.config

        def inner_settle_all_pending(log, reflector, config, wait):
            return settlement.settle_all_pending(log, reflector, config, wait)

        with run_config(local_config):
            return inner_settle_all_pending(self.memory_log, self.reflector, self.config, wait)
