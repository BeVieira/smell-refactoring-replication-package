	def __repr__(self) -> str:
		text = self._truncate_text(self.text, 500)
		return (
			f'AgentHistoryList(status={self.status!r}, success={self.success!r}, text={text!r}, steps={self.steps}, '
			f'duration_s={self.duration_s:.1f}, cost_usd={self.cost_usd!r}, usage={dict(self.usage)!r}, '
			f'error={self.error!r}, messages=<{len(self.messages)} messages>)'
		)

	@staticmethod
	def _truncate_text(text: str, max_length: int) -> str:
		if len(text) <= max_length:
			return text
		else:
			return f'{text[:max_length]}... ({len(text)} chars)'
