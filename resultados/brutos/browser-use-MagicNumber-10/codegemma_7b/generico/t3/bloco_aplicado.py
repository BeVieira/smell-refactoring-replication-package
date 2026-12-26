def main(argv: list[str] | None = None) -> int:
	args = _build_parser().parse_args(argv)
	try:
		expected = _to_browser_use_skill(_read_source(args.source))
	except HarnessMismatch as exc:
		print(exc, file=sys.stderr)
		return 2

	package_copy = DEFAULT_PACKAGE_OUTPUT_PATH
	if not (ROOT / 'browser_use').is_dir():
		package_copy = Path(str(importlib.resources.files('browser_use').joinpath('skills/browser-use/SKILL.md')))

	if args.check:
		stale = False
		for output_path in args.output or [DEFAULT_REPO_OUTPUT_PATH, package_copy]:
			actual = _read_file(output_path)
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

	for output_path in args.output or [DEFAULT_REPO_OUTPUT_PATH, package_copy]:
		_write_file(output_path, expected)
		print(f'Synced {output_path} from {args.source or "the pinned browser-harness"}')
	return 0

def _read_file(path: Path) -> str:
	return path.read_text(encoding='utf-8') if path.exists() else ''

def _write_file(path: Path, content: str):
	path.parent.mkdir(parents=True, exist_ok=True)
	path.write_text(content, encoding='utf-8')
