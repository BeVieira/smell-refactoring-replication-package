import functools
from questionary import Choice, select

def get_glm_platform_choices():
    return [
        Choice(
            f"Z.AI — api.z.ai (international, uses ZHIPU_API_KEY)",
            value=("glm", "https://api.z.ai/api/paas/v4/"),
        ),
        Choice(
            f"BigModel — open.bigmodel.cn (China, uses ZHIPU_CN_API_KEY)",
            value=("glm-cn", "https://open.bigmodel.cn/api/paas/v4/"),
        ),
    ]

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
