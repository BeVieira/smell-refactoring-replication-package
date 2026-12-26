def usage_and_cost(messages: list[ModelMessage], model_ref: str) -> tuple[dict[str, int], float | None]:
    """Tokens and USD cost of these messages. A gateway response's cost is what the gateway charged (browser_use.charge_usd);
    others are priced by genai-prices. Cost is None when any request has no known price, and for a gateway model
    ('browser-use:...') when any response has no charge: never a retail estimate in place of the charge."""
    
    def parse_provider_and_model(model_ref: str) -> tuple[str, str]:
        if ':' in model_ref:
            provider, model_ref = model_ref.split(':', 1)
            provider = provider.removesuffix('-responses').removesuffix('-chat')
        else:
            provider = 'openai'
        return provider, model_ref

    def calculate_total_usage(messages: list[ModelMessage]) -> dict[str, int]:
        total = {'input': 0, 'output': 0, 'cache_read': 0, 'cache_write': 0, 'requests': 0}
        for m in messages:
            if isinstance(m, ModelResponse):
                u = m.usage
                total['input'] += u.input_tokens
                total['output'] += u.output_tokens
                total['cache_read'] += u.cache_read_tokens
                total['cache_write'] += u.cache_write_tokens
                total['requests'] += 1
        return total

    def calculate_cost(messages: list[ModelMessage], provider: str, model_ref: str) -> float | None:
        cost = 0.0
        for m in messages:
            if isinstance(m, ModelResponse):
                if (charge := gateway_charge(m)) is not None:
                    cost += charge
                    continue
                if provider == 'browser-use':
                    return None
                served = m.model_name
                names = [served] if served and not served.startswith(model_ref) else [served, model_ref]
                for name in dict.fromkeys(filter(None, names)):
                    try:
                        cost += float(calc_price(m.usage, model_ref=name, provider_id=provider).total_price)
                        break
                    except Exception:
                        continue
                else:
                    return None
        return cost

    provider, model_ref = parse_provider_and_model(model_ref)
    total_usage = calculate_total_usage(messages)
    cost = calculate_cost(messages, provider, model_ref)
    return total_usage, cost
