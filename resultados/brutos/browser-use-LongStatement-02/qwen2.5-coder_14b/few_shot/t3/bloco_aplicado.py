	class Agent:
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
	        judge = kwargs.pop('use_judge', judge)
	        judge_context = kwargs.pop('ground_truth', judge_context)
	        self.use_vision = kwargs.get('use_vision') is not False
	        for name in [n for n in kwargs if n in IGNORED]:
	            hint = REMOVED[name]
	            if (name, kwargs.pop(name)) != ('use_vision', False):
	                logger.warning(f'Agent({name}=...) is ignored in browser-use 1.0' + (f': {hint}' if hint else '.'))
	        if kwargs:
	            raise _unsupported(kwargs, 'Agent')
	        _check_task_arg(task)
	        self._validate_bool(web_search, 'web_search')
	        self._validate_bool(highlight_actions, 'highlight_actions')
	        self._validate_bool(judge, 'judge')
	        self._validate_type(judge_context, str, 'judge_context')
	        self._validate_max_context_chars(max_context_chars)
	        if llm is None and os.environ.get('DEFAULT_LLM'):
	            logger.warning('DEFAULT_LLM is set but browser-use 1.0 does not read it: this run uses bu-4.0. Pass llm=... instead.')
	        self._validate_reasoning(reasoning)
	        self._validate_browser_and_session(browser, browser_session)
	        browser = browser or browser_session or Browser()
	        self._validate_type(browser, Browser, 'browser')
	        tools = tools or controller
	        self._validate_type(tools, Tools, 'tools')
	        self._validate_sensitive_data(sensitive_data)
	        self._warn_short_sensitive_data(sensitive_data)
	        self.task, self.llm, self.browser, self.tools = task, as_chat_model(llm), browser, tools
	        self._tasks = [task]
	        fast = gateway_alias(self.llm) in ('bu-fast', 'bu-ultrafast')
	        self.mode = check_mode(mode if mode is not None else 'ultrafast' if fast else 'default')
	        self.output_model_schema = output_model_schema or str
	        self._validate_output_model_schema()
	        self.sensitive_data = dict(sensitive_data or {})
	        self.extend_system_message, self.reasoning = extend_system_message or '', reasoning
	        self.web_search, self.max_context_chars, self.highlight_actions = web_search, max_context_chars, highlight_actions
	        self.judge, self.judge_context = judge, judge_context or None
	        self._judge_cost: float | None = None
	        self._final_page: BinaryContent | None = None
	        self._search: WebSearch | None = None
	        self._workspace = Path(workspace).expanduser().absolute() if workspace else None
	        self._agent: Any = None
	        self._gateway: ChatBrowserUse | None = None
	        self._preflighted = False
	        self._model: Any = None
	        self._model_name = self._model_ref = self._provider = ''
	        self._repl: Repl | None = None
	        self._history: list[ModelMessage] | None = None
	        self._compacted: dict[str, Any] = {}
	        self._continue = False
	        self._runner: asyncio.Runner | None = None
	        self._running = False
	        self._custom_workspace = workspace is not None
	        self._downloads: list[Path] = []
	        self._sync = False
	        self._reports = RunReports()

	    def _validate_bool(self, value, name):
	        if not isinstance(value, bool):
	            raise TypeError(f'{name} must be True or False, not {value!r}')

	    def _validate_type(self, value, expected_type, name):
	        if value is not None and not isinstance(value, expected_type):
	            raise TypeError(f'{name} must be {expected_type.__name__}, not {type(value).__name__}')

	    def _validate_max_context_chars(self, value):
	        if value is not None and (type(value) is not int or value < 1):
	            raise ValueError(f'max_context_chars must be a positive int or None, not {value!r}')

	    def _validate_reasoning(self, value):
	        if value not in REASONING:
	            raise ValueError(f"reasoning must be 'low', 'medium', 'high' or None, not {value!r}")

	    def _validate_browser_and_session(self, browser, browser_session):
	        if browser and browser_session:
	            raise ValueError('Pass browser=... or browser_session=..., not both')

	    def _validate_sensitive_data(self, value):
	        if value is not None and not isinstance(value, dict):
	            raise TypeError(
	                "sensitive_data must be a dict: {'name': 'value'} or {'https://site.com': {'name': 'value'}}, "
	                f'not {type(value).__name__}'
	            )

	    def _warn_short_sensitive_data(self, value):
	        if value is not None:
	            short = sorted({n for n, v, _ in scoped_secrets(value) if 0 < len(v) < SHORT_SECRET})
	            if short:
	                logger.warning(
	                    f'sensitive_data {", ".join(short)}: values under {SHORT_SECRET} characters are redacted only where they '
	                    'stand alone, not inside longer words or numbers; a longer value is safer.'
	                )

	    def _validate_output_model_schema(self):
	        try:
	            TypeAdapter(self.output_model_schema).json_schema()
	        except Exception as e:
	            raise TypeError(
	                'output_model_schema must be a type (a Pydantic model, list[Model], Literal[...]), not '
	                f'{self.output_model_schema!r:.100}. For a JSON-schema dict use pydantic_ai.StructuredDict(schema).'
	            ) from e
