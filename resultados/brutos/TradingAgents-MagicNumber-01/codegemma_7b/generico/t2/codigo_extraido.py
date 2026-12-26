def format_tokens(n):
    """Format token count for display."""
    magnitude = int(math.log10(n))
    suffixes = ['k', 'M', 'G', 'T']
    if magnitude >= 3:
        return f"{n / 10**magnitude:.1f}{suffixes[magnitude - 3]}"
    return str(n)
