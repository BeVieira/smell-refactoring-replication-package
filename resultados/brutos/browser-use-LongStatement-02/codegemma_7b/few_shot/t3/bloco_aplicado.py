	def __init__(
	    self,
	    task: str,
	    llm: Any = None,
	    *,
	    browser: Browser | None = None,
	    browser_session: Browser | None = None,
	    tools: Tools | None = None,
	    controller: Tools | None = None,
	    output_model_schema: Any = None,
	    sensitive_data: dict[str, str | dict[str, str]] | None = None,
	    extend_system_message: str | None = None,
	    reasoning: str | None = None,
	    mode: str | None = None,
	    workspace: str | Path | None = None,
	    web_search: bool = False,
	    max_context_chars: int | None = None,
	    highlight_actions: bool = True,
	    judge: bool = True,
	    judge_context: str | None = None,
	    **kwargs: Any,
	):
	    # 0.x use_judge and ground_truth: the same options under their old names
	    judge = kwargs.pop('use_judge', judge)
	    judge_context = kwargs.pop('ground_truth', judge_context)
	    # 0.x use_vision=False: no screenshot reaches the model (privacy, cost, text-only models); kept, not ignored
	    self.use_vision = kwargs.get('use_vision') is not False
	    for name in [n for n in kwargs if n in IGNORED]:
	        hint = REMOVED[name]
	        if (name, kwargs.pop(name)) != ('use_vision', False):
	            logger.warning(f'Agent({name}=...) is ignored in browser-use 1.0' + (f': {hint}' if hint else '.'))
	    if kwargs:
	        raise _unsupported(kwargs, 'Agent')
	    _check_task_arg(task)
	    if not isinstance(web_search, bool):
	        raise TypeError(f'web_search must be True or False, not {web_search!r}')
	    if not isinstance(highlight_actions, bool):
	        raise TypeError(f'highlight_actions must be True or False, not {highlight_actions!r}')
	    if not isinstance(judge, bool):
	        raise TypeError(f'judge must be True or False, not {judge!r}')
	    if judge_context is not None and not isinstance(judge_context, str):
	        raise TypeError(f'judge_context must be a str or None, not {type(judge_context).__name__}')
	    if max_context_chars is not None and (type(max_context_chars) is not int or max_context_chars < 1):
	        raise ValueError(f'max_context_chars must be a positive int or None, not {max_context_chars!r}')
	    if llm is None and os.environ.get('DEFAULT_LLM'):  # 0.x read it; 1.0 runs (and bills) the default instead
	        logger.warning('DEFAULT_LLM is set but browser-use 1.0 does not read it: this run uses bu-4.0. Pass llm=... instead.')
	    if reasoning not in REASONING:  # a typo would start (and bill) a browser, then 400 on the first model request
	        raise ValueError(f"reasoning must be 'low', 'medium', 'high' or None, not {reasoning!r}")
	    if browser and browser_session:
	        raise ValueError('Pass browser=... or browser_session=..., not both')
	    browser = browser or browser_session or Browser()
	    if not isinstance(browser, Browser):
	        raise TypeError(f'browser must be browser_use.Browser, not {type(browser).__name__}. See MIGRATING.md.')
	    tools = tools or controller
	    if tools is not None and not isinstance(tools, Tools):
	        raise TypeError(f'tools must be browser_use.Tools, not {type(tools).__name__}')
	    if sensitive_data is not None and not isinstance(sensitive_data, dict):
	        raise TypeError(
	            "sensitive_data must be a dict: {'name': 'value'} or {'https://site.com': {'name': 'value'}}, "
	            f'not {type(sensitive_data).__name__}'
	        )
	    short = sorted({n for n, v, _ in scoped_secrets(sensitive_data) if 0 < len(v) < SHORT_SECRET})  # raises on non-str
	    if short:
	        logger.warning(
	            f'sensitive_data {", ".join(short)}: values under {SHORT_SECRET} characters are redacted only where they '
	            'stand alone, not inside longer words or numbers; a longer value is safer.'
	        )
	    self.task, self.llm, self.browser, self.tools = task, as_chat_model(llm), browser, tools
	    self._tasks = [task]  # every task this agent ran (follow-ups too): telemetry never sends their text
