class StorageSystemMixin:
    def __init__(self, storage_file: str, url: Optional[str] = None):
        self._storage_tools = _StorageTools(self)
        self.storage_file = storage_file
        self.url = url
        self.lock = RLock()
        self.connection = db_connect(self.storage_file, check_same_thread=False)
        self.connection.execute("PRAGMA journal_mode=WAL")
        self.cursor = self.connection.cursor()
        self._setup_database()
        log.debug(f'Storage system loaded with arguments (storage_file="{storage_file}", url="{url}")')

    def _setup_database(self):
        self._storage_tools.create_table(self.cursor)

    def save(self, element: HtmlElement, identifier: str):
        url = self._get_base_url()
        element_data = self._storage_tools.element_to_dict(element)
        with self.lock:
            self._save_to_db(url, identifier, element_data)

    def retrieve(self, identifier: str) -> Optional[Dict[str, Any]]:
        url = self._get_base_url()
        with self.lock:
            result = self._retrieve_from_db(url, identifier)
            if result:
                return self._storage_tools.load_pickle(result[0])
        return None

    def _save_to_db(self, url, identifier, element_data):
        self.cursor.execute(
            """
            INSERT OR REPLACE INTO storage (url, identifier, element_data)
            VALUES (?, ?, ?)
            """,
            (url, identifier, self._storage_tools.dumps(element_data)),
        )
        self.connection.commit()

    def _retrieve_from_db(self, url, identifier):
        self.cursor.execute(
            "SELECT element_data FROM storage WHERE url = ? AND identifier = ?",
            (url, identifier),
        )
        return self.cursor.fetchone()

class _StorageTools:
    def __init__(self, storage_system):
        self.storage_system = storage_system

    @staticmethod
    def create_table(cursor):
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS storage (
                id INTEGER PRIMARY KEY,
                url TEXT,
                identifier TEXT,
                element_data BLOB,
                UNIQUE (url, identifier)
            )
        """)

    @staticmethod
    def element_to_dict(element):
        return element.to_dict()

    @staticmethod
    def dumps(data):
        return pickle.dumps(data)

    @staticmethod
    def loads(data):
        return pickle.loads(data)
