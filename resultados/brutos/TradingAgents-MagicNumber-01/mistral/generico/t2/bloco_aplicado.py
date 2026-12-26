def K_FORMATTER(n):
    def formatter(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            formatted = func(*args, **kwargs)
            if isinstance(formatted, str):
                return f"{float(formatted[:-1])/n:.1f}{'k' if n >= 1 else ''}{formatted[-1]}"
            return formatted
        return wrapper
    return formatter

K_FORMATTER(1000)(format_number)
