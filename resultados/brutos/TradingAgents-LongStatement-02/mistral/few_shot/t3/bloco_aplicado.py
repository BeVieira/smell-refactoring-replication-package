def EFFORT_CHOICES():
    return [
        questionary.Choice("High (recommended)", "high"),
        questionary.Choice("Medium (balanced)", "medium"),
        questionary.Choice("Low (faster, cheaper)", "low"),
    ]

def EFFORT_STYLE():
    return [
        ("selected", "fg:cyan noinherit"),
        ("highlighted", "fg:cyan noinherit"),
        ("pointer", "fg:cyan noinherit"),
    ]

def ask_anthropic_effort() -> str | None:
    choices = EFFORT_CHOICES()
    style = EFFORT_STYLE()

    return questionary.select(
        "Select Effort Level:",
        choices=choices,
        style=style
    ).ask()
