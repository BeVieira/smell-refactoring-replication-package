def _get_root_cause(e: BaseException) -> BaseException:
    seen = set()
    root = e
    while root is not None and id(root) not in seen:
        seen.add(id(root))
        root = root.__cause__ or root.__context__
    return root

def described(e: BaseException) -> str:
    text = f'{type(e).__name__}: {e}'
    root = _get_root_cause(e)
    if root is not None and str(root) and str(root) not in text:
        text += f' ({type(root).__name__}: {root})'
    return text
