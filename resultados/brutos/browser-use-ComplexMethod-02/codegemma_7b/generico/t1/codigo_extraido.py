from typing import cast

def usage_and_cost(messages: list[ModelMessage], model_ref: str) -> tuple[dict[str, int], float | None]:
    """Tokens and USD cost of these messages."""
    total = {'input': 0, 'output': 0, 'cache_read': 0, 'cache_write': 0, 'requests': 0}
    cost: float | None = 0.0

    for message in messages:
        if isinstance(message, ModelResponse):
            total['input'] += message.usage.input_tokens
            total['output'] += message.usage.output_tokens
            total['cache_read'] += message.usage.cache_read_tokens
            total['cache_write'] += message.usage.cache_write_tokens
            total['requests'] += 1

            if cost is None:
                continue

            charge = gateway_charge(message)
            if charge is not None:
                cost += charge
                continue

            provider = cast(str, message.model_name).split(':', 1)[0].removesuffix('-responses').removesuffix('-chat')
            try:
                cost += float(calc_price(message.usage, model_ref=model_ref, provider_id=provider).total_price)
            except Exception:
                pass

    return total, cost
