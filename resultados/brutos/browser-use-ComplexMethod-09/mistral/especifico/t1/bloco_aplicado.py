	def _get_name_or_guid(path: Path) -> str:
	    if path.name != path.stem:
	        return path.stem
	    with contextlib.suppress(OSError):
	        for line in (STATE / 'downloads.jsonl').read_text(encoding='utf-8').splitlines():
	            with contextlib.suppress(ValueError, AttributeError):
	                if json.loads(line).get('guid') == path.stem:
	                    return json.loads(line).get('name')
	    return path.stem

	def name_download(self, params: dict) -> None:
	    guid = str(params.get('guid') or '')
	    if not guid or os.environ.get('BU_REMOTE_BROWSER') == '1':
	        return
	    path = Path(params['filePath']) if params.get('filePath') else STATE.absolute().parent / 'downloads' / guid
	    name = _get_name_or_guid(path)
	    with self.lock:
	        if self.names.get(guid) is None:
	            self.names[guid] = name
	    with contextlib.suppress(OSError):
	        name_download(path, name)
