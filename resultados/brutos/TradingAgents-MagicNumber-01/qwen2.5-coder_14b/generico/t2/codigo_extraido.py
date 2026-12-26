def format_tokens(n):
    """Format token count for display."""
    THOUSAND = 1000
    if n >= THOUSAND:
        return f"{n / THOUSAND:.1f}k"
    return str(n)
