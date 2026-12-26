TOKEN_THRESHOLD = 1000


def format_tokens(n):
    """Format token count for display."""
    if n >= TOKEN_THRESHOLD:
        return f"{n/TOKEN_THRESHOLD:.1f}k"
    return str(n)
