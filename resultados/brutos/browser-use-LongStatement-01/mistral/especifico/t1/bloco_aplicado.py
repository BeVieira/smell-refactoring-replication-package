	async def prepare_model_request(self, ctx: RunContext[Session], request_context: ModelRequestContext):
	    settings = request_context.model_settings or {}
	    _deadlines(ctx.deps, settings, request_context.model, MODEL_TIMEOUT_S)
	    request_context.model_settings = settings
	    return request_context

	def _deadlines(deps, settings, model, timeout_s):
	    """The request's deadline, per attempt: a retry after the provider's Retry-After kept the deadline computed
	    before the sleep and ran past the delivery turn's start (status timeout, no answer)."""
	    settings["deadline_per_attempt"] = timeout_s
	    deps.model_deadline_per_attempt.set(settings["deadline_per_attempt"])
