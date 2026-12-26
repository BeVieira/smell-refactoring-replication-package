KILO = 1000

def format_tokens(n):
    if n >= KILO:
        return f"{n/KILO:.1f}k"
    return str(n)
