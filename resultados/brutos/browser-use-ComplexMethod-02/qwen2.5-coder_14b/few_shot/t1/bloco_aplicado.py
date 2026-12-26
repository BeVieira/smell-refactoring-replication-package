def usage_and_cost(messages: list[ModelMessage], model_ref: str) -> tuple[dict[str, int], float | None]:
    """Tokens and USD cost of these messages. A gateway response's cost is what the gateway charged (browser_use.charge_usd);
    others are priced by genai-prices. Cost is None when any request has no known price, and for a gateway model
    ('browser-use:...') when any response has no charge: never a retail estimate in place of the charge."""
    total = {'input': 0, 'output': 0, 'cache_read': 0, 'cache_write': 0, 'requests': 0}
    cost: float | None = 0.0
    provider = 'openai'
    if ':' in model_ref:  # 'anthropic:claude-...'; the eval passes a bare OpenAI name
        provider, model_ref = model_ref.split(':', 1)
        provider = provider.removesuffix('-responses').removesuffix('-chat')
    
    for m in messages:
        if isinstance(m, ModelResponse):
            update_total_usage(total, m.usage)
            total['requests'] += 1
            if cost is None:
                continue
            cost = calculate_cost(m, cost, provider, model_ref)
    
    return total, cost

def update_total_usage(total: dict[str, int], usage: Usage):
    total['input'] += usage.input_tokens
    total['output'] += usage.output_tokens
    total['cache_read'] += usage.cache_read_tokens
    total['cache_write'] += usage.cache_write_tokens

def calculate_cost(m: ModelResponse, cost: float, provider: str, model_ref: str) -> float | None:
    if (charge := gateway_charge(m)) is not None:
        return cost + charge
    if provider == 'browser-use':
        return None
    
    served = m.model_name
    names = [served] if served and not served.startswith(model_ref) else [served, model_ref]
    for name in dict.fromkeys(filter(None, names)):
        try:
            cost += float(calc_price(m.usage, model_ref=name, provider_id=provider).total_price)
            return cost
        except Exception:
            continue
    return None
