	async def before_model_request(self, ctx: RunContext[Session], request_context: ModelRequestContext):
	    pruned = _prune_images(ctx.messages)
	    if pruned is not None:
	        ctx.messages[:] = pruned
	        request_context.messages = pruned.copy()

	    if not ctx.run_step >= ctx.max_steps and time.monotonic() - ctx.started < ctx.delivery_at():
	        return request_context

	    ctx.finalizing = True
	    ctx.rec.delivery()
	    ctx.enqueue(DELIVER_NOW)

	    settings = dict(request_context.model_settings or {})
	    settings['tool_choice'] = delivery_tool_choice(request_context.model, settings)
	    request_context.model_settings = settings

	    return request_context
