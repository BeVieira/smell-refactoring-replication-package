def format_tokens(n):
    """Format token count for display."""
    def format_number(value, unit):
        return f"{value:.1f}{unit}"

    def is_large_number(value):
        return value >= 1000

    if is_large_number(n):
        return format_number(n / 1000, 'k')
    return str(n)
