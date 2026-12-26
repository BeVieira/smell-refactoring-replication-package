	async def before_model_request(self, ctx: RunContext[Session], request_context: ModelRequestContext):
	    s = ctx.deps
	    s.messages = ctx.messages
	    pruned_messages = _prune_images(ctx.messages)
	    if pruned_messages is not None:
	        ctx.messages[:] = pruned_messages
	        request_context.messages = pruned_messages.copy()

	    if not s.finalizing:
	        self._check_budget(ctx, s)

	    if s.finalizing:
	        self._update_request_context(request_context, s)

	    return request_context

	def _check_budget(self, ctx: RunContext[Session], s: Any):
	    if ctx.run_step >= s.max_steps:
	        s.budget_hit = 'max_steps'
	    elif time.monotonic() - s.started >= s.delivery_at():
	        s.budget_hit = 'timeout'

	    if s.budget_hit:
	        s.finalizing = True
	        s.rec.delivery()
	        ctx.enqueue(DELIVER_NOW)

	def _update_request_context(self, request_context: ModelRequestContext, s: Any):
	    settings = dict(request_context.model_settings or {})
	    settings['tool_choice'] = delivery_tool_choice(request_context.model, settings)
	    request_context.model_settings = cast(Any, settings)
