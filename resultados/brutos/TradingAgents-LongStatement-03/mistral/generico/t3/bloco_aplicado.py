def get_glm_platform_choices():
    return [
        Choice("Z.AI — api.z.ai (international, uses ZHIPU_API_KEY)", ("glm", "https://api.z.ai/api/paas/v4/")),
        Choice("BigModel — open.bigmodel.cn (China, uses ZHIPU_CN_API_KEY)", ("glm-cn", "https://open.bigmodel.cn/api/paas/v4/"))
    ]

def Choice(name, value):
    return name, value

@functools.lru_cache(maxsize=None)
def ask_glm_region() -> tuple[str, str]:
    choices = get_glm_platform_choices()
    return select(
        "Select GLM platform:",
        choices=choices,
        style=questionary.Style([
            ("selected", "fg:cyan noinherit"),
            ("highlighted", "fg:cyan noinherit"),
            ("pointer", "fg:cyan noinherit"),
        ]),
    ).ask()
