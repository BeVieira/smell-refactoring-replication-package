	async def prepare_model_request(self, ctx: RunContext[Session], request_context: ModelRequestContext):
	    settings = request_context.model_settings or {}
	    _deadlines(ctx.deps, settings, request_context.model, MODEL_TIMEOUT_S)
	    request_context.model_settings = settings
	    return request_context

	def _set_deadline(deadline, deps, model):
	    """Sets the request's deadline, per attempt."""
	    deps.model_deadline_per_attempt.set(deadline)

	def _deadlines(deps, settings, model, timeout_s):
	    settings["deadline_per_attempt"] = timeout_s
	    _set_deadline(settings["deadline_per_attempt"], deps, model)
