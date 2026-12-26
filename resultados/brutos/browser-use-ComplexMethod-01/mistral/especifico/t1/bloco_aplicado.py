	async def _prune_and_update_messages(self, ctx: RunContext[Session], pruned=None):
	    s = ctx.deps
	    s.messages = ctx.messages
	    if pruned is not None:
	        ctx.messages[:] = pruned
	        request_context = ctx.copy()
	        request_context.messages = pruned.copy()
	        return request_context

	    if not s.finalizing:
	        if ctx.run_step >= s.max_steps:
	            s.budget_hit = 'max_steps'
	        elif time.monotonic() - s.started >= s.delivery_at():
	            s.budget_hit = 'timeout'
	        if s.budget_hit:
	            s.finalizing = True
	            s.rec.deliver()
	            ctx.enqueue(DELIVER_NOW)

	    if s.finalizing:
	        settings = dict(request_context.model_settings or {})
	        settings['tool_choice'] = delivery_tool_choice(request_context.model, settings)
	        request_context.model_settings = settings
	        return request_context

	    return await self.before_model_request(ctx, request_context)

	async def before_model_request(self, ctx: RunContext[Session], request_context: ModelRequestContext):
	    return await self._prune_and_update_messages(ctx, _prune_images(ctx.messages))
