def usage_and_cost(messages: list[ModelMessage], model_ref: str) -> tuple[dict[str, int], float | None]:
    total = {'input': 0, 'output': 0, 'cache_read': 0, 'cache_write': 0, 'requests': 0}
    cost: float | None = 0.0
    provider = _get_provider(model_ref)

    for m in messages:
        if isinstance(m, ModelResponse):
            _update_total(total, m.usage)
            if cost is None:
                continue
            if _get_charge(m) is not None:
                cost += _get_charge(m)
                continue
            _set_cost_if_known(cost, provider, m)

    return total, cost

def _get_provider(model_ref: str) -> str:
    if ':' in model_ref:
        provider, model_ref = model_ref.split(':', 1)
        provider = provider.removesuffix('-responses').removesuffix('-chat')
    return provider

def _update_total(total: dict[str, int], usage: ModelUsage) -> None:
    total['input'] += usage.input_tokens
    total['output'] += usage.output_tokens
    total['cache_read'] += usage.cache_read_tokens
    total['cache_write'] += usage.cache_write_tokens
    total['requests'] += 1

def _get_charge(m: ModelResponse) -> float | None:
    return gateway_charge(m) if m.model_name.startswith('browser-use') else None

def _set_cost_if_known(cost: float | None, provider: str, m: ModelMessage) -> None:
    served = m.model_name
    names = [served] if served and not served.startswith(model_ref) else [served, model_ref]
    for name in dict.fromkeys(names):
        try:
            cost += float(calc_price(m.usage, model_ref=name, provider_id=provider).total_price)  # cache writes too
            break
        except Exception:  # - unknown price: try the next name
            continue
    if cost is not None and cost != 0.0:
        cost = None
