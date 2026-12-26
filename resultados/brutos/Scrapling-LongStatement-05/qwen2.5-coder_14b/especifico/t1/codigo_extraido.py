    def __init__(self, storage_file: str, url: Optional[str] = None):
        """
        :param storage_file: File to be used to store elements' data.
        :param url: URL of the website we are working on to separate it from other websites data

        """
        super().__init__(url)
        self.storage_file = storage_file
        self.lock = RLock()  # Better than Lock for reentrancy
        self.connection = self._create_connection()
        self.cursor = self.connection.cursor()
        self._setup_database()
        self._log_initialization(storage_file, url)

    def _create_connection(self) -> Connection:
        # >SQLite default mode in the earlier version is 1 not 2 (1=thread-safe 2=serialized)
        # `check_same_thread=False` to allow it to be used across different threads.
        connection = db_connect(self.storage_file, check_same_thread=False)
        # WAL (Write-Ahead Logging) allows for better concurrency.
        connection.execute("PRAGMA journal_mode=WAL")
        return connection

    def _log_initialization(self, storage_file: str, url: Optional[str]) -> None:
        log.debug(f'Storage system loaded with arguments (storage_file="{storage_file}", url="{url}")')
