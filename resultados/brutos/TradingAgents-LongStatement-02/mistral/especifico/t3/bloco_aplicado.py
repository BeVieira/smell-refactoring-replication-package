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

    def format_choice(choice, style):
        return {
            'text': choice.text,
            'style': style
        }

    formatted_choices = [format_choice(choice, style) for choice, style in choices_and_style]
    return questionary.select(
        "Select Effort Level:",
        choices=formatted_choices,
    ).ask()
