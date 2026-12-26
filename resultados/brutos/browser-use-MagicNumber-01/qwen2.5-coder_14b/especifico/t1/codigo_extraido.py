def check_delivery(ctx: RunContext[Session], value: Any) -> None:
    """One-shot repair: a placeholder or links to unwritten files. Not on the run's last request (the repair after the
    delivery-only turn): nothing can follow it, and the refused result was lost (status max_steps, ''). There the
    result is delivered and the problem logged."""
    s = ctx.deps
    text = as_text(value)
    if s.checked_delivery:
        return
    problem = None  # (what is wrong, the retry's stats cause)
    # '...', '' (a one-character answer like '7' is fine); a structured result with no value in it: Sonnet 5.5 sent
    # finish({"authors": []}, success=False) with 34 authors in the REPL
    if not re.search(r'[^\W_]', text) or (not isinstance(value, str) and _holds_nothing(json.loads(text))):
        problem = (f'The result {text[:MAX_PREVIEW_LENGTH]!r} is a placeholder, not the answer.', 'delivery_placeholder')
    else:
        missing = sorted(
            {
                t
                for t in LINK.findall(text) + FILE.findall(text)
                if not re.match(r'^([a-z][\w+.-]*:|#|//)', t, re.I)
                # downloads land in workspace/downloads; an answer names them by file name
                and not any((d / t.split('#')[0]).exists() for d in (s.repl.workspace, s.repl.workspace / 'downloads'))
            }
        )
        if missing:
            problem = (f'These linked files do not exist in the workspace: {", ".join(missing[:MAX_MISSING_FILES])}.', 'delivery_missing_files')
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

MAX_PREVIEW_LENGTH = 20
MAX_MISSING_FILES = 10
