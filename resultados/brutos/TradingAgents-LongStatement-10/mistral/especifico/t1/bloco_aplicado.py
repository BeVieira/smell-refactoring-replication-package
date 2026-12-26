    def settle_all_pending(self, wait: bool = True) -> settlement.Settlement:
        config = self.config
        def_settle_all_pending = settlement.settle_all_pending
        return def_settle_all_pending(self.memory_log, self.reflector, config, wait=wait)
