def usage_and_cost(messages: list[ModelMessage], model_ref: str) -> tuple[dict[str, int], float | None]:
	"""Tokens and USD cost of these messages."""
	total = {'input': 0, 'output': 0, 'cache_read': 0, 'cache_write': 0, 'requests': 0}
	cost: float | None = 0.0
	provider = 'openai'

	for m in messages:
		if isinstance(m, ModelResponse):
			u = m.usage
			total['input'] += u.input_tokens
			total['output'] += u.output_tokens
			total['cache_read'] += u.cache_read_tokens
			total['cache_write'] += u.cache_write_tokens
			total['requests'] += 1
			if cost is None:
				continue

			if (charge := gateway_charge(m)) is not None:
				cost += charge
				continue

			if provider == 'browser-use':
				cost = None
				continue

			served = m.model_name
			names = [served] if served and not served.startswith(model_ref) else [served, model_ref]

			for name in dict.fromkeys(filter(None, names)):
				try:
					cost += float(calc_price(u, model_ref=name, provider_id=provider).total_price)
					break
				except Exception:
					continue

			else:
				cost = None

	return total, cost
