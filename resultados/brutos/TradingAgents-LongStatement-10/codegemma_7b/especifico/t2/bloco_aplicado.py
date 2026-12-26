    def settle_all_pending(self, wait: bool = True) -> settlement.Settlement:
        """Settle every ticker's decisions whose holding window has now traded (#1445)."""
        with run_config(self.config):
            return settlement.settle_pending(self.memory_log, self.reflector, self.config, wait=wait)
