	from typing import Any, Dict, List, Optional
	import time
	from copy import deepcopy
	from collections.abc import Sequence

	class Context:
	    def __init__(self, deps: Any, messages: List[str]):
	        self.deps = deps
	        self.messages = messages

	    def prune_images(self) -> Optional[List[str]]:
	        return _prune_images(self.messages)

	    def update_messages(self, pruned: Optional[List[str]]):
	        if pruned is not None:
	            self.messages[:] = pruned

	    def update_request_messages(self, pruned: Optional[List[str]]):
	        if pruned is not None:
	            self.deps.messages = pruned.copy()

	    def should_finalize(self) -> bool:
	        s = self.deps
	        max_steps = s.max_steps
	        started = s.started
	        delivery_at = s.delivery_at
	        budget_hit = s.budget_hit

	        if not s.finalizing:
	            if self.run_step >= max_steps or time.monotonic() - started >= delivery_at():
	                s.budget_hit = budget_hit = 'timeout' if budget_hit is None else budget_hit
	            s.finalizing = bool(budget_hit)
	            if s.finalizing:
	                s.rec.delivery()
	                self.enqueue(DELIVER_NOW)
	        return s.finalizing

	    def update_model_settings(self, model: Any) -> None:
	        settings: Dict[str, Any] = {**(self.model_settings or {})}
	        settings['tool_choice'] = delivery_tool_choice(model, settings)
	        self.model_settings = cast(Any, settings)

	async def before_model_request(ctx: Context, request_context: ModelRequestContext):
	    ctx.update_messages(ctx.prune_images())
	    if not ctx.should_finalize():
	        if ctx.run_step >= ctx.deps.max_steps or time.monotonic() - ctx.deps.started >= ctx.deps.delivery_at():
	            ctx.deps.budget_hit = 'timeout'
	        ctx.deps.budget_hit = ctx.deps.budget_hit or 'max_steps'
	        ctx.deps.finalizing = True
	        ctx.deps.rec.delivery()
	        ctx.enqueue(DELIVER_NOW)
	    if ctx.deps.finalizing:
	        ctx.update_request_messages(ctx.messages)
	        ctx.update_model_settings(request_context.model)
	    return request_context
