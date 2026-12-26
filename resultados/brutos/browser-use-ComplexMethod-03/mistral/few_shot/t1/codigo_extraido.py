def described(e: BaseException) -> str:
    text = f'{type(e).__name__}: {e}'
    if isinstance(e, ModelConnectionError):
        root = e
        seen = {id(e)}
        while (cause := root.__cause__ or root.__context__) is not None:
            if id(cause) not in seen:
                root = cause
                seen.add(id(root))
        if root is not e and str(root) and str(root) not in text:
            text += f' ({type(root).__name__}: {root})'
    return text

def _get_root_cause(e: BaseException) -> BaseException:
    root = e
    seen = {id(e)}
    while (cause := root.__cause__ or root.__context__) is not None:
        if id(cause) not in seen:
            root = cause
            seen.add(id(root))
    return root

