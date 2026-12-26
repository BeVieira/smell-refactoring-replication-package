    import logging
    from typing import Optional, Union, Any
    from pathlib import Path

    class LogCounterHandler(logging.Handler):
        def __init__(self):
            super().__init__()
            self.counts = {level: 0 for level in logging._levelToName.values()}

        def emit(self, record):
            self.counts[record.levelname] += 1

    class SessionConfigurationError(Exception):
        pass

    class SessionManager:
        def __init__(self):
            self.sessions = []

        def __len__(self):
            return len(self.sessions)

        def add_session(self, session):
            self.sessions.append(session)

    class CrawlerEngine:
        pass

    class AsyncPath:
        pass

    class Spider:
        def __init__(self, crawldir: Optional[Union[str, Path, AsyncPath]] = None, interval: float = 300.0):
            """Initialize the spider.

            :param crawldir: Directory for checkpoint files. If provided, enables pause/resume.
            :param interval: Seconds between periodic checkpoint saves (default 5 minutes).
            """
            if self.name is None:
                raise ValueError(f"{self.__class__.__name__} must have a name.")

            self.logger = self._setup_logger()
            self.crawldir: Optional[Path] = Path(crawldir) if crawldir else None
            self._interval = interval
            self._engine: Optional[CrawlerEngine] = None
            self._original_sigint_handler: Any = None

            self._session_manager = SessionManager()
            self._configure_sessions()

            if len(self._session_manager) == 0:
                raise SessionConfigurationError(f"{self.__class__.__name__}.configure_sessions() did not add any sessions")

            self.logger.info("Spider initialized")

        def _setup_logger(self):
            logger = logging.getLogger(f"scrapling.spiders.{self.name}")
            logger.setLevel(self.logging_level)
            logger.handlers.clear()
            logger.propagate = False  # Don't propagate to parent 'scrapling' logger

            formatter = logging.Formatter(
                fmt=self.logging_format.format(spider_name=self.name), datefmt=self.logging_date_format
            )

            # Add a log counter handler to track log counts by level
            self._log_counter = LogCounterHandler()
            logger.addHandler(self._log_counter)

            console_handler = logging.StreamHandler()
            console_handler.setFormatter(formatter)
            logger.addHandler(console_handler)

            if self.log_file:
                Path(self.log_file).parent.mkdir(parents=True, exist_ok=True)
                file_handler = logging.FileHandler(self.log_file, encoding=self.log_file_encoding)
                file_handler.setFormatter(formatter)
                logger.addHandler(file_handler)

            return logger

        def _configure_sessions(self):
            try:
                self.configure_sessions(self._session_manager)
            except Exception as e:
                raise SessionConfigurationError(f"Error in {self.__class__.__name__}.configure_sessions(): {e}") from e
