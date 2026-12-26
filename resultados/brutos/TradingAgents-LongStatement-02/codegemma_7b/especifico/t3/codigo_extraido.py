def ask_anthropic_effort() -> str | None:
    """Ask for Anthropic effort level."""

    choices = [
        questionary.Choice("High (recommended)", "high"),
        questionary.Choice("Medium (balanced)", "medium"),
        questionary.Choice("Low (faster, cheaper)", "low"),
    ]

    def create_style():
        return questionary.Style([
            ("selected", "fg:cyan noinherit"),
            ("highlighted", "fg:cyan noinherit"),
            ("pointer", "fg:cyan noinherit"),
        ])

    return questionary.select(
        "Select Effort Level:",
        choices=choices,
        style=create_style(),
    ).ask()
