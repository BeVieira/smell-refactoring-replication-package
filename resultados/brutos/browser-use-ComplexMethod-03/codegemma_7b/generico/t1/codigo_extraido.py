from typing import Any

def described(e: BaseException) -> str:
    """Describes an exception with its root cause."""
    text = f'{type(e).__name__}: {e}'
    root = e
    seen = {id(e)}

    while (cause := root.__cause__ or root.__context__) is not None and id(cause) not in seen:
        root = cause
        seen.add(id(root))

    if root is not e and str(root) and str(root) not in text:
        text += f' ({type(root).__name__}: {root})'

    return text
