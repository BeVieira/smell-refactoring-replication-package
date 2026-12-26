def described(e: BaseException) -> str:
    """The run's error line. A connection failure names its transport cause: the OpenAI SDK says only 'Connection
    error.' for a refused connect, a DNS failure and running out of file descriptors alike (gwscale F1: 100 Agents
    on macOS's 256 open files read 'ModelConnectionError: Connection error.')."""
    text = f'{type(e).__name__}: {e}'
    if isinstance(e, ModelConnectionError):
        text = append_root_cause_text(e, text)
    return text

def append_root_cause_text(e: ModelConnectionError, text: str) -> str:
    root, seen = e, {id(e)}
    while (cause := root.__cause__ or root.__context__) is not None and id(cause) not in seen:
        root = cause
        seen.add(id(root))
    if root is not e and str(root) and str(root) not in text:
        text += f' ({type(root).__name__}: {root})'
    return text
