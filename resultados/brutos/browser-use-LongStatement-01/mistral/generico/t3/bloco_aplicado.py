	async def prepare_model_request(self, ctx: RunContext[Session], request_context: ModelRequestContext):
	    def _deadlines(settings: dict[str, Any], model, timeout_s: float):
	        settings['deadline_per_attempt'] = timeout_s
	        return settings

	    request_context.model_settings = _deadlines(ctx.deps, request_context.model_settings or {}, request_context.model, MODEL_TIMEOUT_S)
	    return request_context
