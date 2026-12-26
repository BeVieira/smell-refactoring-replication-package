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

        message = f" - {type(attempt.converter).__name__} threw {attempt.exc_info[0].__name__} with message: {attempt.exc_info[1]}\n"

        if isinstance(attempt.exc_info[1], UnicodeDecodeError):
            message += (
                "The charset may have been automatically guessed incorrectly. "
                "If you didn't specify the charset, please retry with an explicitly defined one.\n"
            )

        return message
