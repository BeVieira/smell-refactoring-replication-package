	def _rename_download(path, name):
	    if path.name != guid:
	        return
	    with self.lock:
	        self.names[guid] = name
	        with contextlib.suppress(OSError):
	            name_download(path, name)

	def name_download(self, params: dict) -> None:
	    guid = str(params.get('guid') or '')
	    if not guid or os.environ.get('BU_REMOTE_BROWSER') == '1':
	        return
	    path = Path(params['filePath']) if params.get('filePath') else STATE.absolute().parent / 'downloads' / guid
	    _rename_download(path, name)
