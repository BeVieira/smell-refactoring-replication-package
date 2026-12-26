	MAX_TEXT_LENGTH = 500

	class AgentHistoryList:
		def __repr__(self) -> str:
			text = self._truncate_text()
			return (
				f'AgentHistoryList(status={self.status!r}, success={self.success!r}, text={text!r}, steps={self.steps}, '
				f'duration_s={self.duration_s:.1f}, cost_usd={self.cost_usd!r}, usage={dict(self.usage)!r}, '
				f'error={self.error!r}, messages=<{len(self.messages)} messages>)'
			)

		def _truncate_text(self) -> str:
			if len(self.text) <= MAX_TEXT_LENGTH:
				return self.text
			return f'{self.text[:MAX_TEXT_LENGTH]}... ({len(self.text)} chars)'
