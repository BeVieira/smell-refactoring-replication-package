	def __repr__(self) -> str:
	    """Without .messages: the transcript (screenshots included) made print(result) about 565 KB."""
	    text = self._truncate_text(self.text, 500)
	    messages_count = len(self.messages)
	    return (
	        f'AgentHistoryList(status={self.status!r}, success={self.success!r}, text={text!r}, steps={self.steps}, '
	        f'duration_s={self.duration_s:.1f}, cost_usd={self.cost_usd!r}, usage={dict(self.usage)!r}, '
	        f'error={self.error!r}, messages=<{messages_count} messages>)'
	    )

	def _truncate_text(self, text: str, max_length: int) -> str:
	    if len(text) <= max_length:
	        return text
	    return f'{text[:max_length]}... ({len(text)} chars)'
