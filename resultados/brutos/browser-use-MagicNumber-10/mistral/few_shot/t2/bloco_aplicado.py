REPO_OUTPUT_PATH = DEFAULT_REPO_OUTPUT_PATH
HARNESS_OUTPUT_PATH = Path(importlib.resources.files('browser_use').joinpath('skills/browser-use')).resolve()
CHECK_OUTPUT_PATHS = [REPO_OUTPUT_PATH, HARNESS_OUTPUT_PATH]

def get_harness_output_path() -> Path:
    return HARNESS_OUTPUT_PATH

def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    harness_output_path = get_harness_output_path()
    HARNESS_SKILL_PATH = harness_output_path.joinpath('SKILL.md')
    CHECK_OUTPUT_PATHS.append(HARNESS_SKILL_PATH)
    ... # rest of the code remains the same
