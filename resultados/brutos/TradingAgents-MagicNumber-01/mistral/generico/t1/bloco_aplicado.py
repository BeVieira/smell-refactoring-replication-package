from functools import wraps

def format_tokens(n):
    def formatter(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            formatted = func(*args, **kwargs)
            if isinstance(formatted, str):
                if n >= 1000:
                    return f"{float(formatted[:-1])/1000:.1f}k{formatted[-1]}"
                return formatted
            return formatted
        return wrapper
    return formatter

@format_tokens(1000)
def format_number(n):
    return str(n)
