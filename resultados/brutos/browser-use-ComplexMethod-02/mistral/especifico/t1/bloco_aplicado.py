def usage_and_cost(messages: list[ModelMessage], model_ref: str) -> tuple[dict[str, int], float | None]:
    total = {'input': 0, 'output': 0, 'cache_read': 0, 'cache_write': 0, 'requests': 0}
    cost: float | None = 0.0
    provider = _get_provider(model_ref)

    for m in messages:
        _process_message(m, total, cost, provider)

    return total, cost

def _get_provider(model_ref: str) -> str:
    if ':' in model_ref:
        provider, model_ref = model_ref.split(':', 1)
        provider = provider.removesuffix('-responses').removesuffix('-chat')
    return provider

def _process_message(m: ModelMessage, total: dict[str, int], cost: float | None, provider: str) -> None:
    if isinstance(m, ModelResponse):
        _update_usage(m, total)
        if cost is not None:
            _update_cost(m, cost)
        elif provider == 'browser-use':
            cost = None
        else:
            _calculate_cost(m, cost)

def _update_usage(m: ModelResponse, total: dict[str, int]) -> None:
    total['input'] += m.usage.input_tokens
    total['output'] += m.usage.output_tokens
    total['cache_read'] += m.usage.cache_read_tokens
    total['cache_write'] += m.usage.cache_write_tokens
    total['requests'] += 1

def _update_cost(m: ModelResponse, cost: float) -> None:
    cost += gateway_charge(m)

def _calculate_cost(m: ModelMessage, cost: float | None) -> None:
    served = m.model_name
    names = [served] if served and not served.startswith(model_ref) else [served, model_ref]
    for name in dict.fromkeys(names):
        try:
            cost += calc_price(m.usage, model_ref=name, provider_id=provider).total_price
            break
        except Exception:
            continue
    if cost is None:
        cost = None
