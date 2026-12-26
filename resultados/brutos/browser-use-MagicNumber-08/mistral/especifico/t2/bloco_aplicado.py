	MAX_BYTES_CONSTANT = 32
	MAX_BYTES_LIMIT = MAX_BYTES_CONSTANT * (2 + 1 + 1)  # Account for commas, colons, and quotes

	def _event(self, job: Job) -> dict[str, Any]:
	    if job.event is not None:
	        return job.event

	    from browser_use.utils import get_browser_use_version

	    started = time.perf_counter_ns()
	    props: dict[str, Any] = {}
	    size = 0
	    for steps, keys in LEVELS:
	        props = job.build(steps, keys)
	        size += len(json.dumps(props, separators=(',', ':'), default=str))
	        if size > MAX_BYTES_LIMIT:
	            break

	    if 'tel_build_us' in props:
	        props.update(
	            tel_build_us=(time.perf_counter_ns() - started) // 1000, tel_bytes=size, tel_prev_send_fail=self.send_failures
	        )
	    props.update({'$lib': 'browser-use', '$lib_version': get_browser_use_version()})
	    job.event = {
	        'event': job.name,
	        'distinct_id': get_or_create_device_id() if self.enabled else os.environ.get('BROWSER_USE_DEVICE_ID') or _PROCESS_ID,
	        'uuid': str(uuid.UUID(job.run_id)) if len(job.run_id) == 32 else job.run_id,
	        'timestamp': job.timestamp,
	        'properties': props,
	    }
	    return job.event
