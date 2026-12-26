	async def prepare_model_request(self, ctx: RunContext[Session], request_context: ModelRequestContext):
	    """Updates the request context with the model settings and deadline."""
	    settings = request_context.model_settings or {}
	    _deadlines(ctx.deps, settings, request_context.model, MODEL_TIMEOUT_S)
	    request_context.model_settings = settings
	    return request_context
