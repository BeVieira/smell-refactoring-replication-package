def format_tokens(n):
    """Format token count for display."""
    suffixes = ['k', 'M', 'G', 'T']
    magnitude = len(suffixes) - 1
    while n >= 10**magnitude:
        n /= 10**magnitude
        magnitude -= 1
    return f"{n:.1f}{suffixes[magnitude]}"
