def get_glm_platform_choices():
    platform_choices = [
        ("Z.AI — api.z.ai (international, uses ZHIPU_API_KEY)", ("glm", "https://api.z.ai/api/paas/v4/")),
        ("BigModel — open.bigmodel.cn (China, uses ZHIPU_CN_API_KEY)", ("glm-cn", "https://open.bigmodel.cn/api/paas/v4/"))
    ]

    choices = []
    for name, value in platform_choices:
        choices.append(Choice(name, value=value))
    return choices

@functools.lru_cache(maxsize=None)
def ask_glm_region() -> tuple[str, str]:
    return select(
        "Select GLM platform:",
        choices=get_glm_platform_choices(),
        style=questionary.Style([
            ("selected", "fg:cyan noinherit"),
            ("highlighted", "fg:cyan noinherit"),
            ("pointer", "fg:cyan noinherit"),
        ]),
    ).ask()
