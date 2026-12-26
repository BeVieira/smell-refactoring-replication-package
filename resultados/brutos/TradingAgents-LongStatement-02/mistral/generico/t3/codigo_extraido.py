class AnthropicEffort:
    HIGH, MEDIUM, LOW, MAX = "high", "medium", "low", "max"

    def get_choices():
        choices = []
        for level in (AnthropicEffort.HIGH, AnthropicEffort.MEDIUM, AnthropicEffort.LOW, AnthropicEffort.MAX):
            choices.append(questionary.Choice(AnthropicEffort.get_label(level), level))
        return choices

    def get_label(level):
        return f"{level.capitalize()} ({level})" if level != AnthropicEffort.MAX else "Max"

    def get_style():
        return questionary.Style([
            ("selected", "fg:cyan noinherit"),
            ("highlighted", "fg:cyan noinherit"),
            ("pointer", "fg:cyan noinherit"),
        ])

    def ask() -> Optional[str]:
        style = AnthropicEffort.get_style()
        return questionary.select(
            "Select Effort Level:",
            choices=AnthropicEffort.get_choices(),
            style=style
        ).ask()
