def ask_glm_region() -> tuple[str, str]:
    """Ask which GLM platform (Z.AI international vs BigModel China) to use.

    Zhipu serves the same GLM models under two brands with separate
    accounts; keys aren't interchangeable. Returns (provider_key, backend_url).
    """
    choices = [
        questionary.Choice(
            "Z.AI — api.z.ai (international, uses ZHIPU_API_KEY)",
            value=("glm", "https://api.z.ai/api/paas/v4/"),
        ),
        questionary.Choice(
            "BigModel — open.bigmodel.cn (China, uses ZHIPU_CN_API_KEY)",
            value=("glm-cn", "https://open.bigmodel.cn/api/paas/v4/"),
        ),
    ]

    style = questionary.Style([
        ("selected", "fg:cyan noinherit"),
        ("highlighted", "fg:cyan noinherit"),
        ("pointer", "fg:cyan noinherit"),
    ])

    return questionary.select(
        "Select GLM platform:",
        choices=choices,
        style=style,
    ).ask()
