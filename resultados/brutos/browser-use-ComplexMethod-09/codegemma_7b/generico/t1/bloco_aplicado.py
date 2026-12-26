	def name_download(self, params: dict) -> None:
	    """Renames downloaded files based on their GUID."""
	    guid = str(params.get('guid') or '')
	    if not guid or os.environ.get('BU_REMOTE_BROWSER') == '1':
	        return

	    path = Path(params['filePath']) if params.get('filePath') else STATE.absolute().parent / 'downloads' / guid
	    if path.name != guid:  # Chrome named it itself
	        return

	    name = self.names.get(guid)
	    if name is None:
	        name = self._find_name_from_history(guid)

	    try:
	        name_download(path, name)
	    except OSError:
	        pass

	def _find_name_from_history(self, guid: str) -> str:
	    """Finds the name of a downloaded file from the history."""
	    for line in (STATE / 'downloads.jsonl').read_text(encoding='utf-8').splitlines():
	        try:
	            data = json.loads(line)
	            if data.get('guid') == guid:
	                return data.get('name')
	        except (ValueError, AttributeError):
	            pass
	    return None
