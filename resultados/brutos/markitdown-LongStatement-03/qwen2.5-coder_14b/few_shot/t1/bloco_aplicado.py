    class ConversionError(Exception):
        def __init__(
            self,
            message: Optional[str] = None,
            attempts: Optional[List[FailedConversionAttempt]] = None,
        ):
            self.attempts = attempts
            self.message = self._build_message(message, attempts)
            super().__init__(self.message)

        def _build_message(self, message, attempts):
            if message is None:
                if attempts is None:
                    return "File conversion failed."
                else:
                    message = f"File conversion failed after {len(attempts)} attempts:\n"
                    for attempt in attempts:
                        message += self._format_attempt(attempt)
            return message

        def _format_attempt(self, attempt):
            if attempt.exc_info is None:
                return f" -  {type(attempt.converter).__name__} provided no execution info.\n"
            else:
                message = f" - {type(attempt.converter).__name__} threw {attempt.exc_info[0].__name__} with message: {attempt.exc_info[1]}\n"
                if isinstance(attempt.exc_info[1], UnicodeDecodeError):
                    message += (
                        "The charset may have been automatically guessed incorrectly. "
                        "If you didn't specify the charset, please retry with an explicitly defined one.\n"
                    )
                return message
