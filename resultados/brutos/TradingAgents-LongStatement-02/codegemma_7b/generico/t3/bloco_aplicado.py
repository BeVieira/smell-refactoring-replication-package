from questionary import Choice, select

def ask_anthropic_effort() -> str:
    """Ask for Anthropic effort level."""
    choices = [
        Choice("High (recommended)", "high"),
        Choice("Medium (balanced)", "medium"),
        Choice("Low (faster, cheaper)", "low"),
    ]

    message = "Select Effort Level:"
    style = Style([
        ("selected", "fg:cyan noinherit"),
        ("highlighted", "fg:cyan noinherit"),
        ("pointer", "fg:cyan noinherit"),
    ])

    # Split the long line into two shorter lines
    half_length = len(message) // 2
    message1 = message[:half_length]
    message2 = message[half_length:]

    return select(message1, choices=choices, style=style).ask() + select(message2, choices=choices, style=style).ask()
