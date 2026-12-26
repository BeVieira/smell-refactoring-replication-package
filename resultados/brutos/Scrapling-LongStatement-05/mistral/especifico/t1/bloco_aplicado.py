    def __init__(self, storage_file: str, url: Optional[str] = None):
        super().__init__(url)
        self._lock = RLock()
        self._connect(storage_file)
        self._setup_database()
        log.debug(f'Storage system loaded with arguments (storage_file="{storage_file}", url="{url}")')

    def _connect(self, storage_file: str):
        self.connection = db_connect(storage_file, check_same_thread=False)
        self.connection.execute("PRAGMA journal_mode=WAL")
        self.cursor = self.connection.cursor()
