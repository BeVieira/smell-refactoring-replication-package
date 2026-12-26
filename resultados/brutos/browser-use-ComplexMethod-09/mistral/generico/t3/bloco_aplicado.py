	def name_download(self, params: dict) -> None:
	    guid = str(params.get('guid', ''))
	    if not guid or os.environ.get('BU_REMOTE_BROWSER') == '1':
	        return

	    path = Path(params['filePath']) if params.get('filePath') else self.state.absolute().parent / 'downloads' / guid

	    if path.name != guid:
	        return

	    with self.lock:
	        name = self.names.get(guid)
	        if name is None:
	            downloads_jsonl = self.state / 'downloads.jsonl'
	            name = next((json.loads(line)['name'] for line in downloads_jsonl.read_text(encoding='utf-8').splitlines() if json.loads(line).get('guid') == guid), None)

	    if name:
	        path.rename(path.with_name(name))
