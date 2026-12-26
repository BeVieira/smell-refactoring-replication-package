	async def before_model_request(self, ctx: RunContext[Session], request_context: ModelRequestContext):
	    s = ctx.deps
	    s.messages = ctx.messages
	    pruned = _prune_images(ctx.messages)
	    if pruned is not None:
	        ctx.messages[:] = pruned
	        request_context.messages = pruned.copy()
    
	    if not s.finalizing:
	        self._check_budget_limits(s, ctx)
    
	    if s.finalizing:
	        self._restrict_request_settings(request_context)
    
	    return request_context

	def _check_budget_limits(self, s, ctx):
	    if ctx.run_step >= s.max_steps:
	        s.budget_hit = 'max_steps'
	    elif time.monotonic() - s.started >= s.delivery_at():
	        s.budget_hit = 'timeout'
    
	    if s.budget_hit:
	        s.finalizing = True
	        s.rec.delivery()
	        ctx.enqueue(DELIVER_NOW)

	def _restrict_request_settings(self, request_context):
	    settings = dict(request_context.model_settings or {})
	    settings['tool_choice'] = delivery_tool_choice(request_context.model, settings)
	    request_context.model_settings = cast(Any, settings)
