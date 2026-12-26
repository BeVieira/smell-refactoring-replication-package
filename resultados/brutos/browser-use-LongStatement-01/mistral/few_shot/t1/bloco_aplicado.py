	def _get_settings(ctx, request_context):
	    settings = dict(request_context.model_settings or {})
	    _deadlines(ctx.deps, settings, request_context.model, MODEL_TIMEOUT_S)
	    return settings

	async def prepare_model_request(self, ctx: RunContext[Session], request_context: ModelRequestContext):
	    request_context.model_settings = _get_settings(ctx, request_context)
	    return request_context
