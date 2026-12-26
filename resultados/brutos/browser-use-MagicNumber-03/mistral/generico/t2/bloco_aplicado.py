	class AgentHistoryList:
	    def __init__(self, status, success, text, steps, duration_s, cost_usd, usage, error, messages):
	        self.status = status
	        self.success = success
	        self.text = text
	        self.steps = steps
	        self.duration_s = duration_s
	        self.cost_usd = cost_usd
	        self.usage = usage
	        self.error = error
	        self.messages = messages

	    def __len__(self):
	        return len(self.messages)

	    def __repr__(self):
	        text = self.text if len(self.text) <= 500 else f'{self.text[:500]}... ({len(self.text)} chars)'
	        return f'AgentHistoryList(status={self.status!r}, success={self.success!r}, text={text!r}, steps={self.steps}, ' \
	               f'duration_s={self.duration_s:.1f}, cost_usd={self.cost_usd!r}, usage={dict(self.usage)!r}, ' \
	               f'error={self.error!r}, messages={len(self.messages)})'
