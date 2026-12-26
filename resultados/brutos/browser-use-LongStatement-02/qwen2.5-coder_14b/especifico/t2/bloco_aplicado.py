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
	    _validate_boolean(web_search, 'web_search')
	    _validate_boolean(highlight_actions, 'highlight_actions')
	    _validate_boolean(judge, 'judge')
	    _validate_string_or_none(judge_context, 'judge_context')
	    _validate_positive_int_or_none(max_context_chars, 'max_context_chars')
	    _validate_default_llm(llm)
	    _validate_reasoning(reasoning)
	    _validate_browser_and_session(browser, browser_session)
	    _validate_tools(tools, controller)
	    _validate_sensitive_data(sensitive_data)
	    _log_short_sensitive_data(sensitive_data)
	    self.task, self.llm, self.browser, self.tools = task, as_chat_model(llm), browser, tools
	    self._tasks = [task]  # every task this agent ran (follow-ups too): telemetry never sends their text
	    fast = gateway_alias(self.llm) in ('bu-fast', 'bu-ultrafast')
	    self.mode = check_mode(mode if mode is not None else 'ultrafast' if fast else 'default')
	    self.output_model_schema = output_model_schema or str
	    _validate_output_model_schema(self.output_model_schema)
	    self.sensitive_data = dict(sensitive_data or {})
	    self.extend_system_message, self.reasoning = extend_system_message or '', reasoning
	    self.web_search, self.max_context_chars, self.highlight_actions = web_search, max_context_chars, highlight_actions
	    self.judge, self.judge_context = judge, judge_context or None
	    self._judge_cost: float | None = None  # the last run's judge cost (telemetry)
	    self._final_page: BinaryContent | None = None  # the last run's final page, for the judge
	    self._search: WebSearch | None = None  # set by _build when search() is on
	    self._workspace = _get_workspace(workspace)
	    self._agent: Any = None
	    self._gateway: ChatBrowserUse | None = None  # set by _build when the model runs on the Browser Use gateway
	    self._preflighted = False
	    self._model: Any = None
	    self._model_name = self._model_ref = self._provider = ''
	    self._repl: Repl | None = None
	    self._history: list[ModelMessage] | None = None
	    self._compacted: dict[str, Any] = {}  # the last run's checkpoint (Compaction): a follow-up keeps sending it
	    self._continue = False
	    self._runner: asyncio.Runner | None = None  # run_sync's event loop, kept while the REPL lives
	    self._running = False
	    self._custom_workspace = workspace is not None
	    self._downloads: list[Path] = []  # what the last stop() copied from a cloud browser (telemetry counts them)
	    self._sync = False  # the current run came from run_sync()
	    self._reports = RunReports()  # report_issue() from the REPL, pointed at each run

	def _validate_boolean(value, name):
	    if not isinstance(value, bool):
	        raise TypeError(f'{name} must be True or False, not {value!r}')

	def _validate_string_or_none(value, name):
	    if value is not None and not isinstance(value, str):
	        raise TypeError(f'{name} must be a str or None, not {type(value).__name__}')

	def _validate_positive_int_or_none(value, name):
	    if value is not None and (type(value) is not int or value < 1):
	        raise ValueError(f'{name} must be a positive int or None, not {value!r}')

	def _validate_default_llm(llm):
	    if llm is None and os.environ.get('DEFAULT_LLM'):
	        logger.warning('DEFAULT_LLM is set but browser-use 1.0 does not read it: this run uses bu-4.0. Pass llm=... instead.')

	def _validate_reasoning(reasoning):
	    if reasoning not in REASONING:
	        raise ValueError(f"reasoning must be 'low', 'medium', 'high' or None, not {reasoning!r}")

	def _validate_browser_and_session(browser, browser_session):
	    if browser and browser_session:
	        raise ValueError('Pass browser=... or browser_session=..., not both')
	    browser = browser or browser_session or Browser()
	    if not isinstance(browser, Browser):
	        raise TypeError(f'browser must be browser_use.Browser, not {type(browser).__name__}. See MIGRATING.md.')
	    return browser

	def _validate_tools(tools, controller):
	    tools = tools or controller
	    if tools is not None and not isinstance(tools, Tools):
	        raise TypeError(f'tools must be browser_use.Tools, not {type(tools).__name__}')
	    return tools

	def _validate_sensitive_data(sensitive_data):
	    if sensitive_data is not None and not isinstance(sensitive_data, dict):
	        raise TypeError(
	            "sensitive_data must be a dict: {'name': 'value'} or {'https://site.com': {'name': 'value'}}, "
	            f'not {type(sensitive_data).__name__}'
	        )

	def _log_short_sensitive_data(sensitive_data):
	    short = sorted({n for n, v, _ in scoped_secrets(sensitive_data) if 0 < len(v) < SHORT_SECRET})  # raises on non-str
	    if short:
	        warning_message = (
	            f'sensitive_data {", ".join(short)}: values under {SHORT_SECRET} characters are redacted only where they '
	            'stand alone, not inside longer words or numbers; a longer value is safer.'
	        )
	        logger.warning(warning_message)

	def _validate_output_model_schema(output_model_schema):
	    try:
	        TypeAdapter(output_model_schema).json_schema()
	    except Exception as e:
	        raise TypeError(
	            'output_model_schema must be a type (a Pydantic model, list[Model], Literal[...]), not '
	            f'{output_model_schema!r:.100}. For a JSON-schema dict use pydantic_ai.StructuredDict(schema).'
	        ) from e

	def _get_workspace(workspace):
	    return Path(workspace).expanduser().absolute() if workspace else None
