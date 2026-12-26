	from typing import Any, Optional

	class Agent:
	    def __init__(
	        self,
	        task: str,
	        llm: Any = None,
	        *,
	        browser: Optional[Browser] = None,
	        browser_session: Optional[Browser] = None,
	        tools: Optional[Tools] = None,
	        controller: Optional[Tools] = None,
	        output_model_schema: Any = None,
	        sensitive_data: Optional[dict[str, str | dict[str, str]]] = None,
	        extend_system_message: Optional[str] = None,
	        reasoning: Optional[str] = None,
	        mode: Optional[str] = None,
	        workspace: Optional[str] = None,
	        web_search: bool = False,
	        max_context_chars: Optional[int] = None,
	        highlight_actions: bool = True,
	        judge: bool = True,
	        judge_context: Optional[str] = None,
	        **kwargs: Any,
	    ):
	        # Use the new name for the judge argument
	        self.judge = kwargs.pop('use_judge', judge)
	        self.judge_context = kwargs.pop('ground_truth', judge_context)

	        # Remove the unused argument
	        kwargs.pop('use_vision', None)

	        # Log warnings for deprecated arguments
	        for name in [n for n in kwargs if n in IGNORED]:
	            logger.warning(f'Agent({name}=...) is ignored in browser-use 1.0.')

	        # Raise an error for unknown arguments
	        if kwargs:
	            raise _unsupported(kwargs, 'Agent')

	        # Perform validations and type checking
	        _check_task_arg(task)
	        if not isinstance(web_search, bool):
	            raise TypeError(f'web_search must be True or False, not {web_search!r}')
	        if not isinstance(highlight_actions, bool):
	            raise TypeError(f'highlight_actions must be True or False, not {highlight_actions!r}')
	        if not isinstance(self.judge, bool):
	            raise TypeError(f'judge must be True or False, not {self.judge!r}')
	        if self.judge_context is not None and not isinstance(self.judge_context, str):
	            raise TypeError(f'judge_context must be a str or None, not {type(self.judge_context).__name__}')
	        if max_context_chars is not None and (type(max_context_chars) is not int or max_context_chars < 1):
	            raise ValueError(f'max_context_chars must be a positive int or None, not {max_context_chars!r}')

	        # Initialize the agent with the given parameters
	        self.task, self.llm, self.browser, self.tools = task, as_chat_model(llm), browser or browser_session or Browser(), tools or controller
	        self._tasks = [task]
	        self.mode = check_mode(mode if mode is not None else 'ultrafast' if gateway_alias(self.llm) in ('bu-fast', 'bu-ultrafast') else 'default')
	        self.output_model_schema = output_model_schema or str
	        self.sensitive_data = dict(sensitive_data or {})
	        self.extend_system_message, self.reasoning = extend_system_message or '', reasoning
	        self.web_search, self.max_context_chars, self.highlight_actions = web_search, max_context_chars, highlight_actions
