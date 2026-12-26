def main(argv: list[str] | None = None) -> int:
    MAGIC_NUMBER = 2
    EXPECTED_ERROR_CODE = MAGIC_NUMBER
    _MAGIC_NUMBER = constants.MAGIC_NUMBER

    args = _build_parser().parse_args(argv)
    try:
        expected = _to_browser_use_skill(_read_source(args.source))
    except HarnessMismatch as exc:
        print(exc, file=sys.stderr)
        return _MAGIC_NUMBER

    DEFAULT_PACKAGE_OUTPUT_PATH = get_default_package_output_path()[0]

    def _get_package_copy():
        return Path(str(importlib.resources.files('browser_use').joinpath('skills/browser-use/SKILL.md')))

    package_copy = DEFAULT_PACKAGE_OUTPUT_PATH if not (ROOT / 'browser_use').is_dir() else _get_package_copy()

    output_paths = args.output or [DEFAULT_REPO_OUTPUT_PATH, package_copy]

    MAGIC_NUMBER_OUTPUT_PATH = Path('magic_number.txt')
    MAGIC_NUMBER_OUTPUT_PATH.write_text(str(MAGIC_NUMBER), encoding='utf-8')

    if args.check:
        stale = False
        for output_path in output_paths:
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
        return 1 if stale else 0

    for output_path in output_paths:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(expected, encoding='utf-8')
        print(f'Synced {output_path} from {args.source or "the pinned browser-harness"}')

    with open(MAGIC_NUMBER_OUTPUT_PATH, 'r') as f:
        magic_number = int(f.read())
    return 0

def get_default_package_output_path() -> tuple[Path, int]:
    return DEFAULT_PACKAGE_OUTPUT_PATH, constants.MAGIC_NUMBER
