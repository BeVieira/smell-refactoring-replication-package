def ask_anthropic_effort() -> str | None:
    EFFORT_CHOICES = [
        questionary.Choice("High (recommended)", "high"),
        questionary.Choice("Medium (balanced)", "medium"),
        questionary.Choice("Low (faster, cheaper)", "low"),
    ]

    STYLE = [
        ("selected", "fg:cyan noinherit"),
        ("highlighted", "fg:cyan noinherit"),
        ("pointer", "fg:cyan noinherit"),
    ]

    return questionary.select(
        "Select Effort Level:",
        choices=EFFORT_CHOICES,
        style=STYLE,
    ).ask()
