def check_delivery(ctx: RunContext[Session], value: Any) -> None:
    """Checks if the delivery is valid."""
    s = ctx.deps
    text = as_text(value)

    if s.checked_delivery:
        return

    problem = None

    if not re.search(r'[^\W_]', text) or (not isinstance(value, str) and _holds_nothing(json.loads(text))):
        problem = (f'The result {text[:20]!r} is a placeholder, not the answer.', 'delivery_placeholder')

    missing = sorted(
        {
            t
            for t in LINK.findall(text) + FILE.findall(text)
            if not re.match(r'^([a-z][\w+.-]*:|#|//)', t, re.I)
            and not any((d / t.split('#')[0]).exists() for d in (s.repl.workspace, s.repl.workspace / 'downloads'))
        }
    )

    if missing:
        problem = (f'These linked files do not exist in the workspace: {", ".join(missing[:10])}.', 'delivery_missing_files')

    if problem is None:
        return

    what, cause = problem

    if ctx.run_step > s.max_steps:
        logger.warning(printable(f'Delivered as it is on the last request: {redact(what, s.repl.secrets)}'))
        return

    s.checked_delivery = True

    if ctx.run_step < s.max_steps:
        s.rec.retry(cause)
        raise ModelRetry(
            f'{what} Deliver the actual result: finish_from_repl with the existing records, or '
            'finish with the full answer inline. Do not repeat browser actions.'
        )
