	MAX_TEXT_LENGTH = 500

	class AgentHistoryList:
	    # ... (rest of the class remains the same)

	    def __repr__(self) -> str:
	        text = self.text if len(self.text) <= MAX_TEXT_LENGTH else f'{self.text[:MAX_TEXT_LENGTH]}... ({len(self.text)} chars)'
	        # ... (rest of the __repr__ method remains the same)
