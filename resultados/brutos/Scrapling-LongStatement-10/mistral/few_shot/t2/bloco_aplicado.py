    def __init__(self, crawldir: Optional[Union[str, Path, AsyncPath]] = None, interval: float = 300.0):
        if self.name is None:
            raise ValueError(f"{self.__class__.__name__} must have a name.")

        self.logger = logging.getLogger(f"scrapling.spiders.{self.name}")
        self.logger.setLevel(self.logging_level)
        self.logger.propagate = False  # Don't propagate to parent 'scrapling' logger

        self._formatter = logging.Formatter(
            fmt=self.logging_format.format(spider_name=self.name), datefmt=self.logging_date_format
        )

        self._log_counter = LogCounterHandler()
        self.logger.addHandler(self._log_counter)

        self._console_handler = logging.StreamHandler()
        self._console_handler.setFormatter(self._formatter)
        self.logger.addHandler(self._console_handler)

        self.initialize_file_handler(self.log_file, self.log_file_encoding)

        self.crawldir = Path(crawldir) if crawldir else None
        self._interval = interval
        self._engine: Optional[CrawlerEngine] = None
        self._original_sigint_handler: Any = None

        self._session_manager = SessionManager()

        self.configure_sessions(self._session_manager)

        if len(self._session_manager) == 0:
            raise SessionConfigurationError(f"{self.__class__.__name__}.configure_sessions() did not add any sessions")

        self.logger.info("Spider initialized")

    def initialize_file_handler(self, log_file: Optional[str] = None, encoding: Optional[str] = None):
        if log_file:
            self._file_handler = logging.FileHandler(log_file, encoding=encoding)
            self._file_handler.setFormatter(self._formatter)
            self.logger.addHandler(self._file_handler)
