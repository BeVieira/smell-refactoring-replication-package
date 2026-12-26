	from typing import Dict, Any, Optional
	from functools import wraps

	class ModelRequestContext:
	    # Original class definition...

	    def __init__(self, *args, **kwargs):
	        super().__init__(*args, **kwargs)
	        self.model_settings = self.model_settings or {}

	def _deadlines(deps: Dict[str, Any], settings: Dict[str, Any], model: Any, timeout_s: float) -> None:
	    settings['deadline_per_attempt'] = timeout_s

	def prepare_model_request(self, ctx: RunContext[Session], request_context: ModelRequestContext) -> ModelRequestContext:
	    settings = request_context.model_settings or {}
	    _deadlines(ctx.deps, settings, request_context.model, MODEL_TIMEOUT_S)
	    request_context.model_settings = cast(Dict[str, Any], settings)
	    return request_context

	prepare_model_request = wraps(prepare_model_request)(prepare_model_request)
