def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    try:
        expected = _to_browser_use_skill(_read_source(args.source))
    except HarnessMismatch as exc:
        print(exc, file=sys.stderr)
        return EXIT_CODE_ERROR
    package_copy = DEFAULT_PACKAGE_OUTPUT_PATH
    if not (ROOT / 'browser_use').is_dir():  # tests run against an installed wheel: check the copy it ships
        package_copy = Path(str(importlib.resources.files('browser_use').joinpath('skills/browser-use/SKILL.md')))
    output_paths = args.output or [DEFAULT_REPO_OUTPUT_PATH, package_copy]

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
        return EXIT_CODE_STALE if stale else EXIT_CODE_SUCCESS

    for output_path in output_paths:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(expected, encoding='utf-8')
        print(f'Synced {output_path} from {args.source or "the pinned browser-harness"}')
    return EXIT_CODE_SUCCESS

# Define exit codes as constants
EXIT_CODE_SUCCESS = 0
EXIT_CODE_ERROR = 2
EXIT_CODE_STALE = 1
