def ask_glm_region() -> tuple[str, str]:
    """Ask which GLM platform (Z.AI international vs BigModel China) to use.

    Zhipu serves the same GLM models under two brands with separate
    accounts; keys aren't interchangeable. Returns (provider_key, backend_url).
    """
    choices = {
        "glm": ("ZHIPU_API_KEY", "api.z.ai"),
        "glm-cn": ("ZHIPU_CN_API_KEY", "open.bigmodel.cn"),
    }
    selected_choice = questionary.select(
        "Select GLM platform:",
        choices=list(choices.keys()),
        style=questionary.Style([
            ("selected", "fg:cyan noinherit"),
            ("highlighted", "fg:cyan noinherit"),
            ("pointer", "fg:cyan noinherit"),
        ]),
    ).ask()

    provider_key, backend_url = choices[selected_choice]

    return provider_key, backend_url
