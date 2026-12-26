	def name_download(self, params: dict) -> None:
	    guid = str(params.get('guid') or '')
	    if not guid or os.environ.get('BU_REMOTE_BROWSER') == '1':
	        return
	    path = Path(params['filePath']) if params.get('filePath') else STATE.absolute().parent / 'downloads' / guid
	    if path.name != guid:
	        return
	    name = self._get_name_for_guid(guid)
	    if name is None:
	        return
	    with contextlib.suppress(OSError):
	        name_download(path, name)

	def _get_name_for_guid(self, guid: str) -> str:
	    with self.lock:
	        name = self.names.get(guid)
	    if name is None:
	        with contextlib.suppress(OSError):
	            for line in (STATE / 'downloads.jsonl').read_text(encoding='utf-8').splitlines():
	                with contextlib.suppress(ValueError, AttributeError):
	                    if (r := json.loads(line)).get('guid') == guid:
	                        name = r.get('name')
	    return name
