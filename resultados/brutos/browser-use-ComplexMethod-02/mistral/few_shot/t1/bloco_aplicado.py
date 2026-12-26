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

def _process_message(m: ModelMessage, total: dict, cost: float | None, provider: str) -> None:
    if isinstance(m, ModelResponse):
        _update_usage(m, total)
        if cost is not None:
            _update_cost(m, cost)
    elif cost is None:
        continue
    else:
        _price_message(m, total, cost, provider)

def _update_usage(m: ModelResponse, total: dict) -> None:
    total['input'] += m.usage.input_tokens
    total['output'] += m.usage.output_tokens
    total['cache_read'] += m.usage.cache_read_tokens
    total['cache_write'] += m.usage.cache_write_tokens
    total['requests'] += 1

def _update_cost(m: ModelResponse, cost: float) -> None:
    if (charge := gateway_charge(m)) is not None:
        cost += charge

def _price_message(m: ModelMessage, total: dict, cost: float | None, provider: str) -> None:
        served = _get_served_model(m)
        for name in [served] if served else [served, model_ref]:
            try:
                cost += float(calc_price(m.usage, model_ref=name, provider_id=provider).total_price)  # cache writes too
                break
            except Exception:  # - unknown price: try the next name
                continue
        if cost is None:
            _update_tokens_only(total)

def _get_served_model(m: ModelMessage) -> str | None:
    served = m.model_name
    return served if served and not served.startswith(model_ref) else None

def _update_tokens_only(total: dict) -> None:
    total['input'] = sum(m.usage.input_tokens for m in messages if isinstance(m, ModelResponse))
    total['output'] = sum(m.usage.output_tokens for m in messages if isinstance(m, ModelResponse))
    total['cache_read'] = sum(m.usage.cache_read_tokens for m in messages if isinstance(m, ModelResponse))
    total['cache_write'] = sum(m.usage.cache_write_tokens for m in messages if isinstance(m, ModelResponse))
    total['requests'] = len(messages)
