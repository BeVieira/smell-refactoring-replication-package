def ask_glm_platform_choice():
    choices = [
        questionary.Choice(
            "Z.AI — api.z.ai (international, uses ZHIPU_API_KEY)",
            value=("glm", "https://api.z.ai/api/paas/v4/")
        ),
        questionary.Choice(
            "BigModel — open.bigmodel.cn (China, uses ZHIPU_CN_API_KEY)",
            value=("glm-cn", "https://open.bigmodel.cn/api/paas/v4/")
        )
    ]

    style = questionary.Style([
        ("selected", "fg:cyan noinherit"),
        ("highlighted", "fg:cyan noinherit"),
        ("pointer", "fg:cyan noinherit"),
    ])

    return questionary.select(
        "Select GLM platform:",
        choices=choices,
        style=style
    ).ask()

def ask_glm_region() -> tuple[str, str]:
    choice = ask_glm_platform_choice()
    return choice
