	MAX_BYTES_CONSTANT = 32
	MAX_BYTES_SEPARATORS_COUNT = 4

	MAX_BYTES_LIMIT = MAX_BYTES_CONSTANT * MAX_BYTES_SEPARATORS_COUNT

	def _event(self, job: Job) -> dict[str, Any]:
	    MAX_BYTES_SEPARATORS = MAX_BYTES_SEPARATORS_COUNT - 2
	    MAX_BYTES_PER_SEPARATOR = MAX_BYTES_CONSTANT / MAX_BYTES_SEPARATORS

	    props: dict[str, Any] = {}
	    size = 0
	    for steps, keys in LEVELS:
	        props = job.build(steps, keys)
	        size += len(json.dumps(props, separators=(',', ':'), default=str))
	        if size > MAX_BYTES_LIMIT:
	            break

	    ...
