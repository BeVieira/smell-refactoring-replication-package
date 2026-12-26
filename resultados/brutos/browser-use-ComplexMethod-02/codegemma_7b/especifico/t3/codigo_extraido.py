def calculate_cost(messages: list[ModelMessage], model_ref: str) -> float | None:
	"""Calculates the USD cost of these messages."""
	cost: float | None = 0.0
	for m in messages:
		if isinstance(m, ModelResponse):
			charge = gateway_charge(m)
			if charge is not None:
				cost += charge
				continue
			try:
				cost += float(calc_price(m.usage, model_ref=model_ref).total_price)
			except Exception:
				cost = None
	return cost
