def ask_anthropic_effort() -> str | None:
    choices = [
        questionary.Choice("High (recommended)", "high"),
        questionary.Choice("Medium (balanced)", "medium"),
        questionary.Choice("Low (faster, cheaper)", "low"),
    ]
    style = [
        ("selected", "fg:cyan noinherit"),
        ("highlighted", "fg:cyan noinherit"),
        ("pointer", "fg:cyan noinherit"),
    ]

    return questionary.select(
        "Select Effort Level:",
        choices=choices,
        style=style
    ).ask()
