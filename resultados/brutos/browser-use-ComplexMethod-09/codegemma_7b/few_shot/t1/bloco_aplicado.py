	def name_download(self, params: dict) -> None:
	    """A Chrome Browser launched saves each download as downloads/<guid> (Browser._send_downloads): give it its own
	    name now, so the cell that downloaded it finds it by that name. A cloud browser's files are not on this machine.
	    Only the reader that drained the completed event renames it (Browser._finish_downloads after this worker)."""
	    guid = str(params.get('guid') or '')
	    if not guid or os.environ.get('BU_REMOTE_BROWSER') == '1':
	        return
	    path = Path(params['filePath']) if params.get('filePath') else STATE.absolute().parent / 'downloads' / guid
	    if path.name != guid:  # Chrome named it itself (behavior 'allow', a browser this worker did not launch)
	        return
	    name = self.names.get(guid)
	    if name is None:  # announced to an earlier worker of this REPL (a reset): its log has the name
	        name = self._find_name_in_logs(guid)
	    with contextlib.suppress(OSError):  # - a file that cannot be renamed keeps its guid name, never lost
	        name_download(path, name)

	    def _find_name_in_logs(self, guid):
	        for line in (STATE / 'downloads.jsonl').read_text(encoding='utf-8').splitlines():
	            try:
	                if (r := json.loads(line)).get('guid') == guid:
	                    return r.get('name')
	            except (ValueError, AttributeError):
	                pass
	        return None
