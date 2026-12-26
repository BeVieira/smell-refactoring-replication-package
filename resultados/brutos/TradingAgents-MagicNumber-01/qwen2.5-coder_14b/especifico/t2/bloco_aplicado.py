def format_tokens(n):
    """Format token count for display."""
    def format_number(value, unit):
        return f"{value:.1f}{unit}"

    THOUSAND = 1000
    if n >= THOUSAND:
        return format_number(n / THOUSAND, 'k')
    return str(n)
