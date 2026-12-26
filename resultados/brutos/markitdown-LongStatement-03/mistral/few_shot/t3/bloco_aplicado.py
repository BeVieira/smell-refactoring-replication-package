    def __init__(self, message: Optional[str] = None, attempts: Optional[List[FailedConversionAttempt]] = None):
        self._attempts = attempts

        if message is None:
            if attempts is None:
                message = "File conversion failed."
            else:
                message = f"File conversion failed after {len(attempts)} attempts:\n"
                self._process_attempts(attempts)

        super().__init__(message)

        def _process_attempts(self, attempts):
            message = ""
            for attempt in attempts:
                if attempt.exc_info is None:
                    message += f" -  {type(attempt.converter).__name__} provided no execution info.\n"
                else:
                    message += f" - {type(attempt.converter).__name__} threw {attempt.exc_info[0].__name__} with message: {attempt.exc_info[1]}\n"

                    if isinstance(attempt.exc_info[1], UnicodeDecodeError):
                        message += (
                            "The charset may have been automatically guessed incorrectly. "
                            "If you didn't specify the charset, please retry with an explicitly defined one.\n"
                        )

            self._message = message
