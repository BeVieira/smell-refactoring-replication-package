	from typing import Dict, Any, List, Tuple
	import json
	import time
	import uuid
	import os
	from browser_use.utils import get_browser_use_version, get_or_create_device_id

	MAX_BYTES = 1024 * 1024  # 1 MB

	LEVELS = [
	    ([1], ['name']),
	    ([2], ['os', 'browser', 'device_model', 'device_brand']),
	    ([3], ['screen_resolution', 'screen_dpi', 'screen_width', 'screen_height']),
	    ([4], ['timezone', 'language', 'country', 'city']),
	    ([5], ['ip', 'latitude', 'longitude', 'carrier']),
	]

	def _event(self, job: Job) -> Dict[str, Any]:
	    event = job.event
	    if event is not None:
	        return event

	    started = time.perf_counter_ns()
	    props: Dict[str, Any] = {}
	    size = 0

	    for steps, keys in LEVELS:
	        props = job.build(steps, keys)
	        size = len(json.dumps(props, separators=(',', ':')))
	        if size <= MAX_BYTES:
	            break

	    if 'tel_build_us' not in props:
	        props['tel_build_us'] = (time.perf_counter_ns() - started) // 1000
	        props['tel_bytes'] = size
	        props['tel_prev_send_fail'] = self.send_failures

	    props.update({'$lib': 'browser-use', '$lib_version': get_browser_use_version()})

	    device_id = get_or_create_device_id() if self.enabled else os.environ.get('BROWSER_USE_DEVICE_ID') or _PROCESS_ID
	    uuid_str = str(uuid.UUID(job.run_id)) if len(job.run_id) == 32 else job.run_id
	    event = {
	        'event': job.name,
	        'distinct_id': device_id,
	        'uuid': uuid_str,
	        'timestamp': job.timestamp,
	        'properties': props,
	    }

	    job.event = event
	    return event
