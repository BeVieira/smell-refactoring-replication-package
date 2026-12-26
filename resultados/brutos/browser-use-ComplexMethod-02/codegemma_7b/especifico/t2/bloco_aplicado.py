def usage_and_cost(messages: list[ModelMessage], model_ref: str) -> tuple[dict[str, int], float | None]:
	"""Tokens and USD cost of these messages."""
	total = calculate_usage(messages)
	cost = calculate_cost(messages, model_ref)
	return total, cost

def calculate_usage(messages: list[ModelMessage]) -> dict[str, int]:
	total = {'input': 0, 'output': 0, 'cache_read': 0, 'cache_write': 0, 'requests': 0}
	for m in messages:
		if isinstance(m, ModelResponse):
			total['input'] += m.usage.input_tokens
			total['output'] += m.usage.output_tokens
			total['cache_read'] += m.usage.cache_read_tokens
			total['cache_write'] += m.usage.cache_write_tokens
			total['requests'] += 1
	return total

def calculate_cost(messages: list[ModelMessage], model_ref: str) -> float | None:
	provider = 'openai'
	if ':' in model_ref:
		provider, model_ref = model_ref.split(':', 1)
		provider = provider.removesuffix('-responses').removesuffix('-chat')
	cost: float | None = 0.0
	for m in messages:
		if isinstance(m, ModelResponse):
			charge = gateway_charge(m)
			if charge is not None:
				cost += charge
				continue
			if provider == 'browser-use':
				cost = None
				continue
			try:
				cost += float(calc_price(m.usage, model_ref=model_ref, provider_id=provider).total_price)
			except Exception:
				cost = None
	return cost
