import re
from typing import Any, Tuple, Optional

def check_delivery(ctx: RunContext[Session], value: Any) -> None:
    """One-shot repair: a placeholder or links to unwritten files. Not on the run's last request (the repair after the
    delivery-only turn): nothing can follow it, and the refused result was lost (status max_steps, ''). There the
    result is delivered and the problem logged."""
    s = ctx.deps
    text = as_text(value)
    if s.checked_delivery:
        return

    problem = detect_problem(ctx, value, text)
    if problem is None:
        return

    what, cause = problem
    if ctx.run_step > s.max_steps:
        logger.warning(printable(f'Delivered as it is on the last request: {redact(what, s.repl.secrets)}'))
        return

    s.checked_delivery = True
    s.rec.retry(cause)
    raise ModelRetry(
        f'{what} Deliver the actual result: finish_from_repl with the existing records, or '
        'finish with the full answer inline. Do not repeat browser actions.'
    )

def detect_problem(ctx: RunContext[Session], value: Any, text: str) -> Optional[Tuple[str, str]]:
    if not re.search(r'[^\W_]', text) or (not isinstance(value, str) and _holds_nothing(json.loads(text))):
        return ('The result {text[:20]!r} is a placeholder, not the answer.', 'delivery_placeholder')

    missing_files = find_missing_files(ctx, text)
    if missing_files:
        return (f'These linked files do not exist in the workspace: {", ".join(missing_files[:10])}.', 'delivery_missing_files')

    return None

def find_missing_files(ctx: RunContext[Session], text: str) -> list:
    links = LINK.findall(text) + FILE.findall(text)
    return sorted(
        {
            t
            for t in links
            if not re.match(r'^([a-z][\w+.-]*:|#|//)', t, re.I)
            and not any((d / t.split('#')[0]).exists() for d in (ctx.deps.repl.workspace, ctx.deps.repl.workspace / 'downloads'))
        }
    )
