from questionary import Choice, select

GLM_CHOICES = [
    Choice("Z.AI — api.z.ai (international, uses ZHIPU_API_KEY)", value=("glm", "https://api.z.ai/api/paas/v4/")),
    Choice("BigModel — open.bigmodel.cn (China, uses ZHIPU_CN_API_KEY)", value=("glm-cn", "https://open.bigmodel.cn/api/paas/v4/")),
]

def ask_glm_region() -> tuple[str, str]:
    """Ask which GLM platform to use."""
    return select(
        "Select GLM platform:",
        choices=GLM_CHOICES,
        style=questionary.Style([
            ("selected", "fg:cyan noinherit"),
            ("highlighted", "fg:cyan noinherit"),
            ("pointer", "fg:cyan noinherit"),
        ]),
    ).ask()
