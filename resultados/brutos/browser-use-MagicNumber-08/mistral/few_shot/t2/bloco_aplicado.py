	def _event(self, job: Job) -> dict[str, Any]:
	    MAX_BYTES = 32
	    UUID_SIZE = len(str(uuid.UUID(bytes=b'0' * MAX_BYTES)))

	    def get_uuid(run_id: str) -> str:
	        if len(run_id) == UUID_SIZE:
	            return str(uuid.UUID(run_id))
	        return run_id

	    return_dict = {}
	    if job.event is not None:
	        return job.event

	    from browser_use.utils import get_browser_use_version

	    started = time.perf_counter_ns()
	    props: dict[str, Any] = {}
	    size = 0
	    for steps, keys in LEVELS:
	        props = job.build(steps, keys)
	        size = len(json.dumps(props, separators=(',', ':'), default=str))
	        if size <= MAX_BYTES:
	            break

	    if 'tel_build_us' in props:
	        props.update(
	            tel_build_us=(time.perf_counter_ns() - started) // 1000, tel_bytes=size, tel_prev_send_fail=self.send_failures
	        )

	    props.update({'$lib': 'browser-use', '$lib_version': get_browser_use_version()})
	    run_id = get_uuid(job.run_id)
	    return_dict = {
	        'event': job.name,
	        'distinct_id': get_or_create_device_id() if self.enabled else os.environ.get('BROWSER_USE_DEVICE_ID') or _PROCESS_ID,
	        'uuid': run_id,
	        'timestamp': job.timestamp,
	        'properties': props,
	    }
	    return return_dict

	def get_uuid_from_run_id(run_id: str) -> str:
	    return get_uuid(run_id)
