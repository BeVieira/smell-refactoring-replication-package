from typing import Optional
import questionary

class AnthropicEffort:
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    MAX = "max"

    @staticmethod
    def choices():
        return [
            questionary.Choice(AnthropicEffort.get_label(level), level)
            for level in (AnthropicEffort.HIGH, AnthropicEffort.MEDIUM, AnthropicEffort.LOW, AnthropicEffort.MAX)
        ]

    @staticmethod
    def get_label(level):
        if level == AnthropicEffort.MAX:
            return "Max"
        return f"{level.capitalize()} ({level})"

    @staticmethod
    def ask() -> Optional[str]:
        style = questionary.Style([
            ("selected", "fg:cyan noinherit"),
            ("highlighted", "fg:cyan noinherit"),
            ("pointer", "fg:cyan noinherit"),
        ])
        return questionary.select(
            "Select Effort Level:",
            choices=AnthropicEffort.choices(),
            style=style
        ).ask()
