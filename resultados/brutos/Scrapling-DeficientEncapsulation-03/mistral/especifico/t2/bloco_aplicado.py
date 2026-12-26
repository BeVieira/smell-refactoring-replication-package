class SQLiteStorageSystem:
    class _SQLiteStorageSystemPrivate:
        def __init__(self, storage_file: str, url: Optional[str] = None):
            self._storage_tools = _StorageTools()
            self.connection = db_connect(storage_file, check_same_thread=False)
            self.connection.execute("PRAGMA journal_mode=WAL")
            self.cursor = self.connection.cursor()
            self._setup_database()

        def _setup_database(self):
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS storage (
                    id INTEGER PRIMARY KEY,
                    url TEXT,
                    identifier TEXT,
                    element_data TEXT,
                    UNIQUE (url, identifier)
                )
            """)
            self.connection.commit()

        def get_storage_tools(self):
            return self._storage_tools

        def save(self, element: HtmlElement, identifier: str) -> None:
            url = self._get_base_url()
            element_data = self.get_storage_tools().element_to_dict(element)
            self._save(url, identifier, element_data)

        def _save(self, url: str, identifier: str, element_data: Dict[str, Any]) -> None:
            with self.lock:
                self.cursor.execute(
                    """
                    INSERT OR REPLACE INTO storage (url, identifier, element_data)
                    VALUES (?, ?, ?)
                    """,
                    (url, identifier, dumps(element_data)),
                )
                self.connection.commit()

        def retrieve(self, identifier: str) -> Optional[Dict[str, Any]]:
            url = self._get_base_url()
            with self.lock:
                self.cursor.execute(
                    "SELECT element_data FROM storage WHERE url = ? AND identifier = ?",
                    (url, identifier),
                )
                result = self.cursor.fetchone()
                if result:
                    return loads(result[0])
                return None

        def close(self):
            self.connection.commit()
            self.cursor.close()
            self.connection.close()

    def __init__(self, storage_file: str, url: Optional[str] = None):
        super().__init__()
        self._private = self._SQLiteStorageSystemPrivate(storage_file, url)
        self.lock = RLock()
        log.debug(f'Storage system loaded with arguments (storage_file="{storage_file}", url="{url}")')

    def _get_base_url(self):
        return self._private._get_base_url()

    def __del__(self):
        self._private.close()
