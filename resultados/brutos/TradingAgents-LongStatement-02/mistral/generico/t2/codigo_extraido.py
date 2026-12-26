class AnthropicEffort:
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    MAX = "max"

    @staticmethod
    def get_choices():
        choices = []
        for level in (AnthropicEffort.HIGH, AnthropicEffort.MEDIUM, AnthropicEffort.LOW, AnthropicEffort.MAX):
            choices.append(questionary.Choice(AnthropicEffort.get_label(level), level))
        return choices

    @staticmethod
    def get_label(level):
        if level == AnthropicEffort.MAX:
            return "Max"
        return f"{level.capitalize()} ({level})"

    @staticmethod
    def get_style():
        return questionary.Style([
            ("selected", "fg:cyan noinherit"),
            ("highlighted", "fg:cyan noinherit"),
            ("pointer", "fg:cyan noinherit"),
        ])

    @staticmethod
    def ask() -> Optional[str]:
        style = AnthropicEffort.get_style()
        return questionary.select(
            "Select Effort Level:",
            choices=AnthropicEffort.get_choices(),
            style=style
        ).ask()
