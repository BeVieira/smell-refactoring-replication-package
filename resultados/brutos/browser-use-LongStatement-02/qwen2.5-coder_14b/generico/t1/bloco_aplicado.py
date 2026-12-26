	from typing import Any, TypeVar, Generic, Type, Dict, List, Optional, Union, Tuple
	from pathlib import Path
	import os
	import asyncio
	from pydantic import TypeAdapter, ValidationError

	T = TypeVar('T')

	class Agent:
	    def __init__(
	        self,
	        task: str,
	        llm: Any = None,
	        *,
	        browser: Optional['Browser'] = None,
	        browser_session: Optional['Browser'] = None,
	        tools: Optional['Tools'] = None,
	        controller: Optional['Tools'] = None,
	        output_model_schema: Any = None,
	        sensitive_data: Optional[Dict[str, Union[str, Dict[str, str]]]] = None,
	        extend_system_message: Optional[str] = None,
	        reasoning: Optional[str] = None,
	        mode: Optional[str] = None,
	        workspace: Optional[Union[str, Path]] = None,
	        web_search: bool = False,
	        max_context_chars: Optional[int] = None,
	        highlight_actions: bool = True,
	        judge: bool = True,
	        judge_context: Optional[str] = None,
	        **kwargs: Any,
	    ):
	        judge = kwargs.pop('use_judge', judge)
	        judge_context = kwargs.pop('ground_truth', judge_context)
	        self.use_vision = kwargs.get('use_vision') is not False
	        self._handle_ignored_kwargs(kwargs)
	        _check_task_arg(task)
	        self._validate_bool(web_search, 'web_search')
	        self._validate_bool(highlight_actions, 'highlight_actions')
	        self._validate_bool(judge, 'judge')
	        self._validate_str_or_none(judge_context, 'judge_context')
	        self._validate_positive_int_or_none(max_context_chars, 'max_context_chars')
	        self._warn_default_llm(llm)
	        self._validate_reasoning(reasoning)
	        self._validate_browser_and_session(browser, browser_session)
	        browser = browser or browser_session or Browser()
	        self._validate_browser_type(browser)
	        tools = tools or controller
	        self._validate_tools_type(tools)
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
	        self._judge_cost: Optional[float] = None
	        self._final_page: Optional['BinaryContent'] = None
	        self._search: Optional['WebSearch'] = None
	        self._workspace = Path(workspace).expanduser().absolute() if workspace else None
	        self._agent: Any = None
	        self._gateway: Optional['ChatBrowserUse'] = None
	        self._preflighted = False
	        self._model: Any = None
	        self._model_name = self._model_ref = self._provider = ''
	        self._repl: Optional['Repl'] = None
	        self._history: Optional[List['ModelMessage']] = None
	        self._compacted: Dict[str, Any] = {}
	        self._continue = False
	        self._runner: Optional[asyncio.Runner] = None
	        self._running = False
	        self._custom_workspace = workspace is not None
	        self._downloads: List[Path] = []
	        self._sync = False
	        self._reports = RunReports()

	    def _handle_ignored_kwargs(self, kwargs: Dict[str, Any]):
	        for name in [n for n in kwargs if n in IGNORED]:
	            hint = REMOVED[name]
	            if (name, kwargs.pop(name)) != ('use_vision', False):
	                logger.warning(f'Agent({name}=...) is ignored in browser-use 1.0' + (f': {hint}' if hint else '.'))
	        if kwargs:
	            raise _unsupported(kwargs, 'Agent')

	    def _validate_bool(self, value: Any, name: str):
	        if not isinstance(value, bool):
	            raise TypeError(f'{name} must be True or False, not {value!r}')

	    def _validate_str_or_none(self, value: Any, name: str):
	        if value is not None and not isinstance(value, str):
	            raise TypeError(f'{name} must be a str or None, not {type(value).__name__}')

	    def _validate_positive_int_or_none(self, value: Any, name: str):
	        if value is not None and (type(value) is not int or value < 1):
	            raise ValueError(f'{name} must be a positive int or None, not {value!r}')

	    def _warn_default_llm(self, llm: Any):
	        if llm is None and os.environ.get('DEFAULT_LLM'):
	            logger.warning('DEFAULT_LLM is set but browser-use 1.0 does not read it: this run uses bu-4.0. Pass llm=... instead.')

	    def _validate_reasoning(self, reasoning: Optional[str]):
	        if reasoning not in REASONING:
	            raise ValueError(f"reasoning must be 'low', 'medium', 'high' or None, not {reasoning!r}")

	    def _validate_browser_and_session(self, browser: Optional['Browser'], browser_session: Optional['Browser']):
	        if browser and browser_session:
	            raise ValueError('Pass browser=... or browser_session=..., not both')

	    def _validate_browser_type(self, browser: 'Browser'):
	        if not isinstance(browser, Browser):
	            raise TypeError(f'browser must be browser_use.Browser, not {type(browser).__name__}. See MIGRATING.md.')

	    def _validate_tools_type(self, tools: Optional['Tools']):
	        if tools is not None and not isinstance(tools, Tools):
	            raise TypeError(f'tools must be browser_use.Tools, not {type(tools).__name__}')

	    def _validate_sensitive_data(self, sensitive_data: Optional[Dict[str, Union[str, Dict[str, str]]]]):
	        if sensitive_data is not None and not isinstance(sensitive_data, dict):
	            raise TypeError(
	                "sensitive_data must be a dict: {'name': 'value'} or {'https://site.com': {'name': 'value'}}, "
	                f'not {type(sensitive_data).__name__}'
	            )

	    def _warn_short_sensitive_data(self, sensitive_data: Optional[Dict[str, Union[str, Dict[str, str]]]]):
	        if sensitive_data:
	            short = sorted({n for n, v, _ in scoped_secrets(sensitive_data) if 0 < len(v) < SHORT_SECRET})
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
