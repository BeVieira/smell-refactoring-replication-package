    from typing import Optional, List

    class FailedConversionAttempt:
        def __init__(self, converter, exc_info=None):
            self.converter = converter
            self.exc_info = exc_info

    class ConversionError(Exception):
        def __init__(
            self,
            message: Optional[str] = None,
            attempts: Optional[List[FailedConversionAttempt]] = None,
        ):
            self.attempts = attempts
            self.message = self._generate_message(message, attempts)
            super().__init__(self.message)

        def _generate_message(self, message: Optional[str], attempts: Optional[List[FailedConversionAttempt]]) -> str:
            if message is None:
                if attempts is None:
                    return "File conversion failed."
                else:
                    return self._generate_attempts_message(attempts)
            return message

        def _generate_attempts_message(self, attempts: List[FailedConversionAttempt]) -> str:
            message = f"File conversion failed after {len(attempts)} attempts:\n"
            for attempt in attempts:
                message += self._format_attempt(attempt)
            return message

        def _format_attempt(self, attempt: FailedConversionAttempt) -> str:
            if attempt.exc_info is None:
                return f" - {type(attempt.converter).__name__} provided no execution info.\n"
            else:
                message = f" - {type(attempt.converter).__name__} threw {attempt.exc_info[0].__name__} with message: {attempt.exc_info[1]}\n"
                if isinstance(attempt.exc_info[1], UnicodeDecodeError):
                    message += (
                        "The charset may have been automatically guessed incorrectly. "
                        "If you didn't specify the charset, please retry with an explicitly defined one.\n"
                    )
                return message
