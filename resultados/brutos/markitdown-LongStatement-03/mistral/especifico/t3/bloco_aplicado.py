    def __init__(self, message: Optional[str] = None, attempts: Optional[List[FailedConversionAttempt]] = None):
        self._attempts = []

        if message is None and attempts is None:
            message = "File conversion failed."
        elif attempts is not None:
            self._attempts = attempts
            message = f"File conversion failed after {len(attempts)} attempts:\n"
            self._process_attempts(attempts)

        super().__init__(message)

        def _process_attempts(self, attempts):
            for attempt in attempts:
                self._process_attempt(attempt)

        def _process_attempt(self, attempt):
            if attempt.exc_info is None:
                self._append_message(f" -  {type(attempt.converter).__name__} provided no execution info.\n")
            else:
                self._append_message(f" - {type(attempt.converter).__name__} threw {attempt.exc_info[0].__name__} with message: {attempt.exc_info[1]}\n")

                if isinstance(attempt.exc_info[1], UnicodeDecodeError):
                    self._append_message(
                        "The charset may have been automatically guessed incorrectly. "
                        "If you didn't specify the charset, please retry with an explicitly defined one.\n"
                    )

        def _append_message(self, message):
            attempt = FailedConversionAttempt(message)
            self._attempts.append(attempt)
            self._update_message()

        def _update_message(self):
            self.message = self._format_message()

        def _format_message(self):
            formatted_message = self.message
            for attempt in self._attempts:
                formatted_message += attempt.message
            return formatted_message

    class FailedConversionAttempt:
        def __init__(self, message):
            self.message = message
