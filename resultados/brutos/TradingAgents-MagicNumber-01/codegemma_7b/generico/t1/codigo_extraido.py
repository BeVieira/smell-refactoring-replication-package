def format_tokens(n):
    """Format token count for display."""
    magnitude = int(math.log10(n))
    if magnitude >= 3:
        return f"{n / 10**magnitude:.1f}{'kMGT'[magnitude - 3]}"
    return str(n)
