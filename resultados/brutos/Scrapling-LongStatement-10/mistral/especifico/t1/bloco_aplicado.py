    def __init__(self, crawldir: Optional[Union[str, Path, AsyncPath]] = None, interval: float = 300.0):
        if self.name is None:
            raise ValueError(f"{self.__class__.__name__} must have a name.")

        self.logger = logging.getLogger(f"scrapling.spiders.{self.name}")
        self.logger.setLevel(self.logging_level)
        self.logger.handlers.clear()
        self.logger.propagate = False  # Don't propagate to parent 'scrapling' logger

        self._format = logging.Formatter(
            fmt=self.logging_format.format(spider_name=self.name), datefmt=self.logging_date_format
        )

        self._log_counter = LogCounterHandler()
        self.logger.addHandler(self._log_counter)

        self._console_handler = logging.StreamHandler()
        self._console_handler.setFormatter(self._format)
        self.logger.addHandler(self._console_handler)

        if self.log_file:
            self._file_path = Path(self.log_file).with_parent(self.log_file.parent).resolve()
            self._file_handler = logging.FileHandler(self._file_path, encoding=self.log_file_encoding)
            self._file_handler.setFormatter(self._format)
            self.logger.addHandler(self._file_handler)

        self.crawldir: Optional[Path] = Path(crawldir) if crawldir else None
        self._interval = interval
        self._engine: Optional[CrawlerEngine] = None
        self._original_sigint_handler: Any = None

        self._session_manager = SessionManager()

        self._configure_sessions(self._session_manager)

        try:
            self._check_sessions()
        except Exception as e:
            raise SessionConfigurationError(f"Error in {self.__class__.__name__}.configure_sessions(): {e}") from e

        self.logger.info("Spider initialized")

    def _configure_sessions(self, session_manager: SessionManager):
        self._session_manager = session_manager
        try:
            self._session_manager.configure(self)
        except Exception as e:
            raise SessionConfigurationError(f"Error in {self.__class__.__name__}.configure_sessions(): {e}")

    def _check_sessions(self):
        if len(self._session_manager) == 0:
            raise SessionConfigurationError(f"{self.__class__.__name__}.configure_sessions() did not add any sessions")
