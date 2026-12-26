    def __init__(
        self,
        message: Optional[str] = None,
        attempts: Optional[List[FailedConversionAttempt]] = None,
    ):
        self.attempts = attempts

        if message is None:
            if attempts is None:
                message = "File conversion failed."
            else:
                message = self._construct_error_message(attempts)

        super().__init__(message)

    def _construct_error_message(self, attempts: List[FailedConversionAttempt]) -> str:
        message = f"File conversion failed after {len(attempts)} attempts:\n"
        for attempt in attempts:
            message += self._get_attempt_message(attempt)

        return message

    def _get_attempt_message(self, attempt: FailedConversionAttempt) -> str:
        if attempt.exc_info is None:
            return f" -  {type(attempt.converter).__name__} provided no execution info."

        message = f" - {type(attempt.converter).__name__} threw {attempt.exc_info[0].__name__} with message: {attempt.exc_info[1]}\n"

        if isinstance(attempt.exc_info[1], UnicodeDecodeError):
            message += self._get_charset_error_message()

        return message

    def _get_charset_error_message(self) -> str:
        return (
            "The charset may have been automatically guessed incorrectly. "
            "If you didn't specify the charset, please retry with an explicitly defined one.\n"
        )
