def ask_glm_region() -> tuple[str, str]:
    """Ask which GLM platform (Z.AI international vs BigModel China) to use.

    Zhipu serves the same GLM models under two brands with separate
    accounts; keys aren't interchangeable. Returns (provider_key, backend_url).
    """
    choices = [
        ("glm", "Z.AI — api.z.ai (international, uses ZHIPU_API_KEY)"),
        ("glm-cn", "BigModel — open.bigmodel.cn (China, uses ZHIPU_CN_API_KEY)"),
    ]
    return questionary.select(
        "Select GLM platform:",
        choices=[questionary.Choice(c[1], value=c[0]) for c in choices],
        style=questionary.Style([
            ("selected", "fg:cyan noinherit"),
            ("highlighted", "fg:cyan noinherit"),
            ("pointer", "fg:cyan noinherit"),
        ]),
    ).ask()
