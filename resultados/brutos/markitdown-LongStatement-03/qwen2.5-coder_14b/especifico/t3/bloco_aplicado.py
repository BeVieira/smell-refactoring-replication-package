    def __init__(
        self,
        message: Optional[str] = None,
        attempts: Optional[List[FailedConversionAttempt]] = None,
    ):
        self.attempts = attempts

        if message is None:
            message = self._generate_message(attempts)

        super().__init__(message)

    def _generate_message(self, attempts: Optional[List[FailedConversionAttempt]]) -> str:
        if attempts is None:
            return "File conversion failed."

        message = f"File conversion failed after {len(attempts)} attempts:\n"
        for attempt in attempts:
            message += self._format_attempt(attempt)

        return message

    def _format_attempt(self, attempt: FailedConversionAttempt) -> str:
        if attempt.exc_info is None:
            return f" -  {type(attempt.converter).__name__} provided no execution info.\n"

        message = self._format_exception_info(attempt.exc_info)
        if isinstance(attempt.exc_info[1], UnicodeDecodeError):
            message += self._format_unicode_decode_error()

        return message

    def _format_exception_info(self, exc_info) -> str:
        return f" - {type(exc_info[0]).__name__} with message: {exc_info[1]}\n"

    def _format_unicode_decode_error(self) -> str:
        return (
            "The charset may have been automatically guessed incorrectly. "
            "If you didn't specify the charset, please retry with an explicitly defined one.\n"
        )
