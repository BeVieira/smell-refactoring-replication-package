def format_tokens(n):
    if n >= 1000:
        return f"{n/1000:.1f}k"
    return str(n)
