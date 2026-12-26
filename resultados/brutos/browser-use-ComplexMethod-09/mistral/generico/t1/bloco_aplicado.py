	from pathlib import Path, PurePath
	import json
	import os
	import contextlib

	class Browser:
	    def __init__(self):
	        self.lock = contextlib.Lock()
	        self.names = {}
	        self.download_path = PurePath('downloads')

	    def name_download(self, params: dict) -> None:
	        guid = str(params.get('guid') or '')
	        if not guid or os.environ.get('BU_REMOTE_BROWSER') == '1':
	            return

	        file_path = Path(params['filePath']) if params.get('filePath') else self.download_path
	        if file_path.name == guid:
	            return

	        with self.lock:
	            self.names[guid] = self.get_name(guid)

	        file_path.rename(self.get_name(guid), replace_existing=True)

	    def get_name(self, guid):
	        if guid in self.names:
	            return self.names[guid]

	        try:
	            name = self.find_name_in_log(guid)
	        except FileNotFoundError:
	            return guid

	        self.names[guid] = name
	        return name

	    def find_name_in_log(self, guid):
	        for line in (self.download_path / 'downloads.jsonl').read_text(encoding='utf-8').splitlines():
	            try:
	                data = json.loads(line)
	                if data['guid'] == guid:
	                    return data['name']
	            except (ValueError, AttributeError):
	                pass
	        raise FileNotFoundError
