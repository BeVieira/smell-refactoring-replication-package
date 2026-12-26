def ask_glm_region() -> tuple[str, str]:
    """Ask which GLM platform (Z.AI international vs BigModel China) to use.

    Zhipu serves the same GLM models under two brands with separate
    accounts; keys aren't interchangeable. Returns (provider_key, backend_url).
    """
    choices = [
        ("Z.AI — api.z.ai (international, uses ZHIPU_API_KEY)", ("glm", "https://api.z.ai/api/paas/v4/")),
        ("BigModel — open.bigmodel.cn (China, uses ZHIPU_CN_API_KEY)", ("glm-cn", "https://open.bigmodel.cn/api/paas/v4/")),
    ]

    style = questionary.Style([
        ("selected", "fg:cyan noinherit"),
        ("highlighted", "fg:cyan noinherit"),
        ("pointer", "fg:cyan noinherit"),
    ])

    def create_choices(choices):
        return [questionary.Choice(label, value) for label, value in choices]

    question = questionary.select(
        "Select GLM platform:",
        choices=create_choices(choices),
        style=style,
    )
    return question.ask()
