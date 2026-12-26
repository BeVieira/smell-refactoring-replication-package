	class AgentHistoryList:
	    MAX_TEXT_LENGTH = 500

	    def __repr__(self) -> str:
	        """Without .messages: the transcript (screenshots included) made print(result) about 565 KB."""
	        text = self.text if len(self.text) <= self.MAX_TEXT_LENGTH else f'{self.text[:self.MAX_TEXT_LENGTH]}... ({len(self.text)} chars)'
	        return (
	            f'AgentHistoryList(status={self.status!r}, success={self.success!r}, text={text!r}, steps={self.steps}, '
	            f'duration_s={self.duration_s:.1f}, cost_usd={self.cost_usd!r}, usage={dict(self.usage)!r}, '
	            f'error={self.error!r}, messages=<{len(self.messages)} messages>)'
	        )
