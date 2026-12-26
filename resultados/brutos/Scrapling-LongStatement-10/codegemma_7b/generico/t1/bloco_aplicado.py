    import logging
    from pathlib import Path
    from typing import Optional, Union

    class Spider:
        def __init__(self, crawldir: Optional[Union[str, Path, AsyncPath]] = None, interval: float = 300.0):
            self.name = self.__class__.__name__  # Ensure name is set
            self.logger = logging.getLogger(f"scrapling.spiders.{self.name}")
            self.logger.setLevel(self.logging_level)
            self.logger.handlers.clear()
            self.logger.propagate = False

            # Configure logging format and handlers
            formatter = logging.Formatter(
                fmt=self.logging_format.format(spider_name=self.name), datefmt=self.logging_date_format
            )
            self.logger.addHandler(logging.StreamHandler(formatter=formatter))
            if self.log_file:
                Path(self.log_file).parent.mkdir(parents=True, exist_ok=True)
                self.logger.addHandler(logging.FileHandler(self.log_file, encoding=self.log_file_encoding, formatter=formatter))

            self.crawldir = Path(crawldir) if crawldir else None
            self._interval = interval
            self._engine = None
            self._original_sigint_handler = None

            self._session_manager = SessionManager()
            self.configure_sessions(self._session_manager)

            if not self._session_manager:
                raise SessionConfigurationError(f"{self.__class__.__name__}.configure_sessions() did not add any sessions")

            self.logger.info("Spider initialized")
