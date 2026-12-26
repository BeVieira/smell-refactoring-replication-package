TOKEN_THRESHOLD = 1000
FORMAT_TOKEN_THRESHOLD = "k"

def format_tokens(n):
    """Format token count for display."""
    if n >= TOKEN_THRESHOLD:
        return f"{n/{TOKEN_THRESHOLD}:{FORMAT_TOKEN_THRESHOLD}}"
    return str(n)
