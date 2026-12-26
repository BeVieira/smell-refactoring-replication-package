    def __init__(self, storage_file: str, url: Optional[str] = None):
        """
        :param storage_file: File to be used to store elements' data.
        :param url: URL of the website we are working on to separate it from other websites data

        """
        super().__init__(url)
        self.storage_file = storage_file
        self.lock = RLock()  # Better than Lock for reentrancy

        # Database connection setup
        self._setup_database()

        # Logging
        self._log_startup()

    def _setup_database(self):
        self.connection = db_connect(self.storage_file, check_same_thread=False)
        self.connection.execute("PRAGMA journal_mode=WAL")
        self.cursor = self.connection.cursor()

    def _log_startup(self):
        log.debug(f'Storage system loaded with arguments (storage_file="{self.storage_file}", url="{self.url}")')
