class SQLiteStorageSystem:
    class _SQLiteStorageSystemPrivate:
        def __init__(self, storage_file: str, url: Optional[str] = None):
            self._storage_tools = _StorageTools()
            self._init_db(storage_file, url)

        def _init_db(self, storage_file: str, url: Optional[str] = None):
            self._connection = db_connect(storage_file, check_same_thread=False)
            self._connection.execute("PRAGMA journal_mode=WAL")
            self._cursor = self._connection.cursor()
            self._setup_database()

        def _setup_database(self):
            self._cursor.execute("""
                CREATE TABLE IF NOT EXISTS storage (
                    id INTEGER PRIMARY KEY,
                    url TEXT,
                    identifier TEXT,
                    element_data TEXT,
                    UNIQUE (url, identifier)
                )
            """)
            self._connection.commit()

        def get_storage_tools(self):
            return self._storage_tools

        def save(self, element: HtmlElement, identifier: str) -> None:
            url = self._get_base_url()
            element_data = self.get_storage_tools().element_to_dict(element)
            self._save(url, identifier, element_data)

        def _save(self, url: str, identifier: str, element_data: Dict[str, Any]) -> None:
            with self._lock:
                self._cursor.execute(
                    """
                    INSERT OR REPLACE INTO storage (url, identifier, element_data)
                    VALUES (?, ?, ?)
                    """,
                    (url, identifier, dumps(element_data)),
                )
                self._connection.commit()

        def retrieve(self, identifier: str) -> Optional[Dict[str, Any]]:
            url = self._get_base_url()
            with self._lock:
                self._cursor.execute(
                    "SELECT element_data FROM storage WHERE url = ? AND identifier = ?",
                    (url, identifier),
                )
                result = self._cursor.fetchone()
                if result:
                    return loads(result[0])
                return None

        def close(self):
            self._connection.commit()
            self._cursor.close()
            self._connection.close()

        @property
        def _lock(self):
            return RLock()

        def _get_base_url(self):
            return self._private._get_base_url()

    def __init__(self, storage_file: str, url: Optional[str] = None):
        self._private = self._SQLiteStorageSystemPrivate(storage_file, url)
        self.log = log

    def __del__(self):
        self._private.close()
