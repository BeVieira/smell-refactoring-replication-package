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
        connection = self._connect_to_database()
        self._configure_connection(connection)
        return connection

    def _connect_to_database(self) -> Connection:
        # `check_same_thread=False` to allow it to be used across different threads.
        return db_connect(self.storage_file, check_same_thread=False)

    def _configure_connection(self, connection: Connection) -> None:
        # WAL (Write-Ahead Logging) allows for better concurrency.
        connection.execute("PRAGMA journal_mode=WAL")

    def _log_initialization(self, storage_file: str, url: Optional[str]) -> None:
        log.debug(f'Storage system loaded with arguments (storage_file="{storage_file}", url="{url}")')
