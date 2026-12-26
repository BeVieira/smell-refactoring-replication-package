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

    choices_and_style = zip(EFFORT_CHOICES, STYLE)
    return questionary.select(
        "Select Effort Level:",
        choices=list(choices_and_style),
    ).ask()
