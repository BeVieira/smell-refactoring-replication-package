def described(e: BaseException) -> str:
    """The run's error line. A connection failure names its transport cause: the OpenAI SDK says only 'Connection
    error.' for a refused connect, a DNS failure and running out of file descriptors alike (gwscale F1: 100 Agents
    on macOS's 256 open files read 'ModelConnectionError: Connection error.')."""
    text = f'{type(e).__name__}: {e}'
    if isinstance(e, ModelConnectionError):
        root_cause = find_root_cause(e)
        if root_cause is not e and str(root_cause) and str(root_cause) not in text:
            text += f' ({type(root_cause).__name__}: {root_cause})'
    return text

def find_root_cause(exception: BaseException) -> BaseException:
    seen = {id(exception)}
    current = exception
    while (cause := current.__cause__ or current.__context__) is not None and id(cause) not in seen:
        current = cause
        seen.add(id(current))
    return current
