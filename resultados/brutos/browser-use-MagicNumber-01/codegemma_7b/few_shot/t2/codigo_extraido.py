DELIVERY_PLACEHOLDER_REGEX = r'[^\W_]'
DELIVERY_MISSING_FILES_REGEX = r'^([a-z][\w+.-]*:|#|//)'

def check_delivery(ctx: RunContext[Session], value: Any) -> None:
	"""One-shot repair: a placeholder or links to unwritten files. Not on the run's last request (the repair after the
	delivery-only turn): nothing can follow it, and the refused result was lost (status max_steps, ''). There the
	result is delivered and the problem logged."""
	s = ctx.deps
	text = as_text(value)
	if s.checked_delivery:
		return
	if not re.search(DELIVERY_PLACEHOLDER_REGEX, text) or (not isinstance(value, str) and _holds_nothing(json.loads(text))):
		raise ModelRetry(f'The result {text[:20]!r} is a placeholder, not the answer.')
	missing = sorted(
		{
			t
			for t in LINK.findall(text) + FILE.findall(text)
			if not re.match(DELIVERY_MISSING_FILES_REGEX, t, re.I)
			# downloads land in workspace/downloads; an answer names them by file name
			and not any((d / t.split('#')[0]).exists() for d in (s.repl.workspace, s.repl.workspace / 'downloads'))
		}
	)
	if missing:
		raise ModelRetry(f'These linked files do not exist in the workspace: {", ".join(missing[:10])}.')
	s.checked_delivery = True
	raise ModelRetry(
		f'Deliver the actual result: finish_from_repl with the existing records, or '
		'finish with the full answer inline. Do not repeat browser actions.'
	)
