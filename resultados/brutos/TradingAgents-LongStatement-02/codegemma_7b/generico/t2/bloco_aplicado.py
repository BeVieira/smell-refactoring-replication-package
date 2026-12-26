from questionary import Choice, select

def ask_anthropic_effort() -> str:
    """Ask for Anthropic effort level."""
    choices = [
        Choice("High (recommended)", "high"),
        Choice("Medium (balanced)", "medium"),
        Choice("Low (faster, cheaper)", "low"),
    ]

    # Split the long line into two shorter lines
    message = "Select Effort Level:"
    style = Style([
        ("selected", "fg:cyan noinherit"),
        ("highlighted", "fg:cyan noinherit"),
        ("pointer", "fg:cyan noinherit"),
    ])

    return select(message, choices=choices, style=style).ask()
