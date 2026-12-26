import difflib
import importlib.resources
import sys
from pathlib import Path
from typing import Iterable, Optional

def main(argv: Optional[list[str]] = None) -> int:
    args = _build_parser().parse_args(argv)
    try:
        expected = _to_browser_use_skill(_read_source(args.source))
    except HarnessMismatch as exc:
        print(exc, file=sys.stderr)
        return EXIT_CODE_ERROR

    package_copy = DEFAULT_PACKAGE_OUTPUT_PATH
    if not (ROOT / 'browser_use').is_dir():
        package_copy = Path(str(importlib.resources.files('browser_use').joinpath('skills/browser-use/SKILL.md')))
    output_paths = args.output or [DEFAULT_REPO_OUTPUT_PATH, package_copy]

    if args.check:
        return _check_and_report_differences(expected, output_paths)

    _write_expected_to_outputs(expected, output_paths)
    return EXIT_CODE_SUCCESS

def _check_and_report_differences(expected: str, output_paths: Iterable[Path]) -> int:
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

def _write_expected_to_outputs(expected: str, output_paths: Iterable[Path]) -> None:
    for output_path in output_paths:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(expected, encoding='utf-8')
        print(f'Synced {output_path} from {args.source or "the pinned browser-harness"}')

# Constants
EXIT_CODE_SUCCESS = 0
EXIT_CODE_ERROR = 2
EXIT_CODE_STALE = 1
