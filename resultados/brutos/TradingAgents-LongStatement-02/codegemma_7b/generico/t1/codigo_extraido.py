from questionary import Choice, select

def ask_anthropic_effort() -> str:
    """Ask for Anthropic effort level."""
    choices = [
        Choice("High (recommended)", "high"),
        Choice("Medium (balanced)", "medium"),
        Choice("Low (faster, cheaper)", "low"),
    ]
    return select(
        "Select Effort Level:",
        choices=choices,
        style=Style([
            ("selected", "fg:cyan noinherit"),
            ("highlighted", "fg:cyan noinherit"),
            ("pointer", "fg:cyan noinherit"),
        ]),
    ).ask()
