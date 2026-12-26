	MAX_BYTES = 32

	def _event(self, job: Job) -> dict[str, Any]:
	    """job.event, built once: properties at the first level that fits MAX_BYTES."""
	    if job.event is not None:
	        return job.event

	    started = time.perf_counter_ns()
	    props = job.build(*LEVELS[0])
	    size = len(json.dumps(props, separators=(',', ':'), default=str))

	    if size <= MAX_BYTES:
	        props.update({
	            'tel_build_us': (time.perf_counter_ns() - started) // 1000,
	            'tel_bytes': size,
	            'tel_prev_send_fail': self.send_failures
	        })

	    props.update({
	        '$lib': 'browser-use',
	        '$lib_version': get_browser_use_version()
	    })

	    event = {
	        'event': job.name,
	        'distinct_id': get_or_create_device_id() if self.enabled else os.environ.get('BROWSER_USE_DEVICE_ID') or _PROCESS_ID,
	        'uuid': str(uuid.UUID(job.run_id)) if len(job.run_id) == 32 else job.run_id,
	        'timestamp': job.timestamp,
	        'properties': props
	    }

	    job.event = event

	    return event
