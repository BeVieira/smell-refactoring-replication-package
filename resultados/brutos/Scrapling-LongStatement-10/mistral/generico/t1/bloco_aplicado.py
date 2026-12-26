    from typing import Optional, Union
    import logging
    import os
    import Path
    from logging.handlers import RotatingFileHandler
    from logging import StreamHandler, Formatter
    from logging.handlers import LogCounterHandler
    from scrapy.utils.log import configure_logging

    class LogCounterHandler(StreamHandler):
        def __init__(self):
            super().__init__()
            self.reset()

        def emit(self, record):
            super().emit(record)
            self.log_counter[record.levelname] += 1

        def reset(self):
            self.log_counter = {level: 0 for level in logging._levelToName.values()}

        def format(self, record):
            return super().format(record) + f" ({self.log_counter[record.levelname]})"

    def configure_logger(name: str, logging_level: int, logging_format: str, logging_date_format: str, log_file: Optional[str] = None, log_file_encoding: str = "utf-8"):
        logger = logging.getLogger(name)
        logger.setLevel(logging_level)
        logger.handlers.clear()
        logger.propagate = False

        formatter = Formatter(
            fmt=logging_format.format(spider_name=name), datefmt=logging_date_format
        )

        console_handler = StreamHandler()
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

        if log_file:
            log_dir = Path(os.path.dirname(log_file))
            log_dir.mkdir(parents=True, exist_ok=True)
            file_handler = RotatingFileHandler(log_file, maxBytes=10485760, backupCount=10)
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)

        log_counter_handler = LogCounterHandler()
        logger.addHandler(log_counter_handler)

        return logger

    class Spider:
        def __init__(self, name: str, crawldir: Optional[Union[str, Path, Path]] = None, interval: float = 300.0):
            self.name = name
            self.logger = configure_logger(f"scrapling.spiders.{self.name}", self.logging_level, self.logging_format, self.logging_date_format, self.log_file, self.log_file_encoding)
            self.crawldir = Path(crawldir) if crawldir else None
            self._interval = interval
            self._engine: Optional[CrawlerEngine] = None
            self._original_sigint_handler: Any = None
            self._session_manager = SessionManager()

            self.configure_sessions(self._session_manager)

            if len(self._session_manager) == 0:
                raise SessionConfigurationError(f"{self.__class__.__name__}.configure_sessions() did not add any sessions")

            self.logger.info("Spider initialized")

    configure_logging(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        log_file="scrapy.log",
        log_file_encoding="utf-8"
    )
