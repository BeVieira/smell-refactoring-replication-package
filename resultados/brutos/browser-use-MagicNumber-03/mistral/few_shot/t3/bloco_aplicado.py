	def __repr__(self) -> str:
	    parts = [
	        f'AgentHistoryList(status={self.status!r}, success={self.success!r}, text={self.text_short!r}, steps={self.steps}, ',
	        f'duration_s={self.duration_s:.1f}, cost_usd={self.cost_usd!r}, usage={dict(self.usage)!r}, ',
	        f'error={self.error!r}, messages=<{len(self.messages)} messages>)'
	    ]

	    if len(self.text) > 500:
	        parts.append(f'text={self.text_long!r},')

	    return ''.join(parts)

	@property
	def text_short(self):
	    return self.text if len(self.text) <= 500 else f'{self.text[:500]}...'

	@property
	def text_long(self):
	    return self.text
