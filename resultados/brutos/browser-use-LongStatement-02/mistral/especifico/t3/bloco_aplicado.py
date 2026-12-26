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
	    self._init_kwargs = kwargs.copy()
	    self._init_judge, self._init_judge_context = self._get_judge_context()
	    self._init_use_vision = self._get_use_vision()

	    ignored = IGNORED
	    for name in [n for n in self._init_kwargs if n in ignored]:
	        hint = REMOVED[name]
	        if (name, self._init_kwargs.pop(name)) != ('use_vision', False):
	            logger.warning(f'Agent({name}=...) is ignored in browser-use 1.0' + (f': {hint}' if hint else '.'))

	    if self._init_kwargs:
	        raise _unsupported(self._init_kwargs, 'Agent')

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
	    if llm is None and os.environ.get('DEFAULT_LLM'):
	        logger.warning('DEFAULT_LLM is set but browser-use 1.0 does not read it: this run uses bu-4.0. Pass llm=... instead.')
	    if reasoning not in REASONING:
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
	    self.task, self._llm, self.browser, self.tools = task, as_chat_model(llm), browser, tools
	    self._tasks = [task]  # every task this agent ran (follow-ups too): telemetry never sends their text
	    # bu-fast and bu-ultrafast are evaluated in ultrafast mode (Google Flights: 0/3 in default mode, 3/3)
	    fast = gateway_alias(self._llm) in ('bu-fast', 'bu-ultrafast')
	    self.mode = check_mode(mode if mode is not None else 'ultrafast' if fast else 'default')
	    self.output_model_schema = output_model_schema or str
	    try:
	        TypeAdapter(self.output_model_schema).json_schema()
	    except Exception as e:
	        raise TypeError(
	            'output_model_schema must be a type (a Pydantic model, list[Model], Literal[...]), not '
	            f'{output_model_schema!r:.100}. For a JSON-schema dict use pydantic_ai.StructuredDict(schema).'
	        ) from e
	    self.sensitive_data = dict(sensitive_data or {})
	    self.extend_system_message, self.reasoning = extend_system_message or '', reasoning
	    self.web_search, self.max_context_chars, self.highlight_actions = web_search, max_context_chars, highlight_actions
	    self.judge, self.judge_context = self._init_judge, self._init_judge_context
	    self._judge_cost: float | None = None  # the last run's judge cost (telemetry)
	    self._final_page: BinaryContent | None = None  # the last run's final page, for the judge
	    self._search: WebSearch | None = None  # set by _build when search() is on
	    self._workspace = Path(workspace).expanduser().absolute() if workspace else None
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

	    def _get_judge_context(self):
	        judge = self._init_kwargs.pop('use_judge', self._init_judge)
	        judge_context = self._init_kwargs.pop('ground_truth', self._init_judge_context)
	        return judge, judge_context

	    def _get_use_vision(self):
	        return self._init_kwargs.get('use_vision') is not False

	    def _split_long_lines(self, lines):
	        max_length = 120
	        result = []
	        for line in lines:
	            if len(line) > max_length:
	                for i in range(0, len(line), max_length):
	                    result.append(line[i:i + max_length])
	            else:
	                result.append(line)
	        return result

	    def __init__(self, *args, **kwargs):
	        lines = self._split_long_lines(__class__.__code__.co_code)
	        exec(compile(''.join(lines), '<string>', 'exec', optimize=2), {}, locals())
