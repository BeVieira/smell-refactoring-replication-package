	def _event(self, job: Job) -> dict[str, Any]:
	    MAX_BYTES_LENGTH = len(b'0')
	    UUID_SIZE = len(str(uuid.UUID(bytes=b'0' * MAX_BYTES_LENGTH)))

	    def get_uuid(run_id: str) -> str:
	        if len(run_id) == UUID_SIZE:
	            return str(uuid.UUID(run_id))
	        return run_id

	    # ... (rest of the code remains the same)

	def get_uuid_from_run_id(run_id: str) -> str:
	    return get_uuid(run_id)
