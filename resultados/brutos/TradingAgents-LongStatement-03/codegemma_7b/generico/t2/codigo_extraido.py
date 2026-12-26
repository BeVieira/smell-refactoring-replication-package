from questionary import Choice, select

GLM_CHOICES = [
    Choice("Z.AI — api.z.ai (international, uses ZHIPU_API_KEY)", value=("glm", "https://api.z.ai/api/paas/v4/")),
    Choice("BigModel — open.bigmodel.cn (China, uses ZHIPU_CN_API_KEY)", value=("glm-cn", "https://open.bigmodel.cn/api/paas/v4/")),
]

def split_glm_choice(choice: Choice) -> tuple[str, str]:
    """Split the GLM choice into platform and API URL."""
    platform, api_url = choice.value
    return platform, api_url

def ask_glm_region() -> tuple[str, str]:
    """Ask which GLM platform to use."""
    choice = select(
        "Select GLM platform:",
        choices=GLM_CHOICES,
        style=questionary.Style([
            ("selected", "fg:cyan noinherit"),
            ("highlighted", "fg:cyan noinherit"),
            ("pointer", "fg:cyan noinherit"),
        ]),
    ).ask()
    return split_glm_choice(choice)

