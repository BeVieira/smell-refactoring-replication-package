def ask_glm_region() -> tuple[str, str]:
    """Ask which GLM platform (Z.AI international vs BigModel China) to use.

    Zhipu serves the same GLM models under two brands with separate
    accounts; keys aren't interchangeable. Returns (provider_key, backend_url).
    """
    choices = [
        ("glm", "Z.AI — api.z.ai (international)"),
        ("glm-cn", "BigModel — open.bigmodel.cn (China)"),
    ]
    selected_choice = questionary.select(
        "Select GLM platform:",
        choices=[questionary.Choice(c[1], value=c[0]) for c in choices],
        style=questionary.Style([
            ("selected", "fg:cyan noinherit"),
            ("highlighted", "fg:cyan noinherit"),
            ("pointer", "fg:cyan noinherit"),
        ]),
    ).ask()

    if selected_choice == "glm":
        provider_key = "ZHIPU_API_KEY"
        backend_url = "api.z.ai"
    else:
        provider_key = "ZHIPU_CN_API_KEY"
        backend_url = "open.bigmodel.cn"

    return provider_key, backend_url
