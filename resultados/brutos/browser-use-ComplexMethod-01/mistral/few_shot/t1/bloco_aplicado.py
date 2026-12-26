	def _prune_images(messages):
	    pruned = None
	    if messages:
	        pruned = [m for m in messages if m.image]
	    return pruned

	def before_model_request(self, ctx: RunContext[Session], request_context: ModelRequestContext):
	    s = ctx.deps
	    s.messages = ctx.messages
	    pruned = _prune_images(ctx.messages)
	    if pruned is not None:
	        ctx.messages[:] = pruned
	        request_context.messages = pruned.copy()

	    if not s.finalizing:
	        if ctx.run_step >= s.max_steps:
	            s.budget_hit = 'max_steps'
	        elif time.monotonic() - s.started >= s.delivery_at():
	            s.budget_hit = 'timeout'
	        if s.budget_hit:
	            s.finalizing = True
	            s.rec.delivery()
	            ctx.enqueue(DELIVER_NOW)

	    if s.finalizing:
	        settings = dict(request_context.model_settings or {})
	        settings['tool_choice'] = delivery_tool_choice(request_context.model, settings)
	        request_context.model_settings = cast(Any, settings)

	    return request_context
