from typing import Optional, Type

class BaseExceptionWithCause:
    def __init__(self, message: str, cause: Optional[BaseException] = None):
        self.message = message
        self.cause = cause

    def __str__(self):
        return self.message

    @property
    def __cause__(self) -> Optional[BaseException]:
        return self.cause

class ModelConnectionError(BaseExceptionWithCause):
    pass

def described(e: BaseException) -> str:
    if isinstance(e, ModelConnectionError):
        e = chain_causes(e)
    return f'{type(e).__name__}: {e}'

def chain_causes(e: BaseException) -> BaseExceptionWithCause:
    root, seen = e, {id(e)}
    while (cause := root.__cause__ or root.__context__) is not None and id(cause) not in seen:
        root = cause
        seen.add(id(root))
    return BaseExceptionWithCause(root.message if root else '', root)
