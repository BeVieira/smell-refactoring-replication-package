def ask_glm_region() -> tuple[str, str]:
    """Ask which GLM platform (Z.AI international vs BigModel China) to use.

    Zhipu serves the same GLM models under two brands with separate
    accounts; keys aren't interchangeable. Returns (provider_key, backend_url).
    """

    choices = [
        ("glm", "Z.AI — api.z.ai (international, uses ZHIPU_API_KEY)", "https://api.z.ai/api/paas/v4/"),
        ("glm-cn", "BigModel — open.bigmodel.cn (China, uses ZHIPU_CN_API_KEY)", "https://open.bigmodel.cn/api/paas/v4/"),
    ]

    choice_index = questionary.select(
        "Select GLM platform:",
        choices=[questionary.Choice(name, value=i) for i, (value, name, _) in enumerate(choices)],
        style=questionary.Style([
            ("selected", "fg:cyan noinherit"),
            ("highlighted", "fg:cyan noinherit"),
            ("pointer", "fg:cyan noinherit"),
        ]),
    ).ask()

    return choices[choice_index][0], choices[choice_index][2]
