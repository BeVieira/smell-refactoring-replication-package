	async def prepare_model_request(self, ctx: RunContext[Session], request_context: ModelRequestContext):
	    """The request's deadline, per attempt: a retry after the provider's Retry-After kept the deadline computed
	    before the sleep and ran past the delivery turn's start (status timeout, no answer)."""
	    settings = dict(request_context.model_settings or {})
	    _set_deadlines(ctx.deps, settings, request_context.model, MODEL_TIMEOUT_S)
	    request_context.model_settings = settings
	    return request_context

	def _set_deadlines(deps, settings, model, timeout):
	    # Assuming _set_deadlines is a helper function that sets deadlines
	    # This is a placeholder implementation
	    pass
