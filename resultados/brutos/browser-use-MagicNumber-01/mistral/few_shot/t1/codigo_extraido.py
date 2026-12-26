MAX_STEPS = 20
PLACEHOLDER_THRESHOLD = 20
MISSING_FILES_LIMIT = 10

def check_delivery(ctx: RunContext[Session], value: Any) -> None:
	s = ctx.deps
	text = as_text(value)
	if s.checked_delivery:
		return
	problem = None
	if not re.search(r'[^\W_]', text) or (not isinstance(value, str) and _holds_nothing(json.loads(text))):
		problem = (f'The result {text[:PLACEHOLDER_THRESHOLD]!r} is a placeholder, not the answer.', 'delivery_placeholder')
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
		if len(missing) > MISSING_FILES_LIMIT:
			problem = (f'These linked files do not exist in the workspace: {", ".join(missing[:MISSING_FILES_LIMIT])}.', 'delivery_missing_files')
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
