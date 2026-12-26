def _get_cause(e):
    root = e
    seen = {id(e)}
    while (cause := root.__cause__ or root.__context__) is not None and id(cause) not in seen:
        root = cause
        seen.add(id(root))
    return root

def described(e: BaseException) -> str:
    text = f'{type(e).__name__}: {e}'
    cause = _get_cause(e)
    if cause is not None and str(cause) and str(cause) not in text:
        text += f' ({type(cause).__name__}: {cause})'
    return text
