	MAGIC_NUMBER = 500

	class AgentHistoryList:
		def __repr__(self) -> str:
			text = self.text if len(self.text) <= MAGIC_NUMBER else f'{self.text[:MAGIC_NUMBER]}... ({len(self.text)} chars)'
			return (
				f'AgentHistoryList(status={self.status!r}, success={self.success!r}, text={text!r}, steps={self.steps}, '
				f'duration_s={self.duration_s:.1f}, cost_usd={self.cost_usd!r}, usage={dict(self.usage)!r}, '
				f'error={self.error!r}, messages=<{len(self.messages)} messages>)'
			)
