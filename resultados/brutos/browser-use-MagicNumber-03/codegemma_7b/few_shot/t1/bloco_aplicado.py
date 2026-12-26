	MAX_TEXT_LENGTH = 500

	def __repr__(self) -> str:
	    text = self.text if len(self.text) <= MAX_TEXT_LENGTH else f'{self.text[:MAX_TEXT_LENGTH]}... ({len(self.text)} chars)'
	    return (
	        f'AgentHistoryList(status={self.status!r}, success={self.success!r}, text={text!r}, steps={self.steps}, '
	        f'duration_s={self.duration_s:.1f}, cost_usd={self.cost_usd!r}, usage={dict(self.usage)!r}, '
	        f'error={self.error!r}, messages=<{len(self.messages)} messages>)'
	    )
