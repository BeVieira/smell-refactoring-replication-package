	def settle(self, cap_ms=800, quiet_ms=80, since=0):
	    CAP_MULTIPLIER = 2
	    QUIET_MULTIPLIER = 1.5

	    cap = cap_ms * CAP_MULTIPLIER
	    quiet = quiet_ms * QUIET_MULTIPLIER

	    # ... rest of the code remains the same ...
