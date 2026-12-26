    from typing import Optional, List, Type, TypeVar, Union
    import traceback

    class FailedConversionAttempt:
        def __init__(self, converter: Type[Union[Exception, str]], exc_info: Optional[tuple] = None):
            self.converter = converter
            self.exc_info = exc_info

    class ConversionError(Exception):
        def __init__(self, message: str):
            super().__init__(message)

    class ConversionFailed(ConversionError):
        def __init__(
            self,
            attempts: Optional[List[FailedConversionAttempt]] = None,
            charset_warning: bool = False,
        ):
            message = "File conversion failed."
            if attempts is not None:
                attempts_str = []
                for attempt in attempts:
                    attempts_str.append(f" - {type(attempt.converter).__name__}")
                    if attempt.exc_info is not None:
                        attempts_str.append(f" threw {attempt.exc_info[0].__name__} with message: {attempt.exc_info[1]}")
                        if isinstance(attempt.exc_info[1], UnicodeDecodeError):
                            if not charset_warning:
                                attempts_str.append(
                                    "The charset may have been automatically guessed incorrectly. "
                                    "If you didn't specify the charset, please retry with an explicitly defined one.\n"
                                )
                                charset_warning = True
                message += "\n" + "\n".join(attempts_str)
            self.message = message

    class Converter:
        def __init__(
            self,
            message: Optional[str] = None,
            attempts: Optional[List[FailedConversionAttempt]] = None,
        ):
            self.attempts = attempts

            if message is None:
                if attempts is None:
                    message = ConversionFailed().message
                else:
                    message = f"{ConversionFailed(attempts).message}"

            super().__init__(message)

            if attempts is not None:
                for attempt in attempts:
                    try:
                        attempt.converter()
                    except Exception as e:
                        self.attempts.append(FailedConversionAttempt(attempt.converter, (type(e), e, traceback.format_exception(type(e), e, e.__traceback__))))
