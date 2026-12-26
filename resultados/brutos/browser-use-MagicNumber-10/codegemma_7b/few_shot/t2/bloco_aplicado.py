DEFAULT_PACKAGE_OUTPUT_PATH = Path(str(importlib.resources.files('browser_use').joinpath('skills/browser-use/SKILL.md')))
DEFAULT_REPO_OUTPUT_PATH = Path('repo_output.txt')

class OutputPathChecker:
    def __init__(self, output_paths):
        self.output_paths = output_paths

    def check(self, expected):
        stale = False
        for output_path in self.output_paths:
            actual = output_path.read_text(encoding='utf-8') if output_path.exists() else ''
            if actual == expected:
                continue
            stale = True
            diff = ''.join(
                difflib.unified_diff(
                    actual.splitlines(keepends=True),
                    expected.splitlines(keepends=True),
                    fromfile=str(output_path),
                    tofile=f'{output_path} (expected)',
                )
            )
            print(diff, file=sys.stderr)
        return stale

def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    try:
        expected = _to_browser_use_skill(_read_source(args.source))
    except HarnessMismatch as exc:
        print(exc, file=sys.stderr)
        return 2

    output_paths = args.output or [DEFAULT_REPO_OUTPUT_PATH, DEFAULT_PACKAGE_OUTPUT_PATH]
    checker = OutputPathChecker(output_paths)

    if args.check:
        return 1 if checker.check(expected) else 0

    for output_path in output_paths:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(expected, encoding='utf-8')
        print(f'Synced {output_path} from {args.source or "the pinned browser-harness"}')
    return 0
