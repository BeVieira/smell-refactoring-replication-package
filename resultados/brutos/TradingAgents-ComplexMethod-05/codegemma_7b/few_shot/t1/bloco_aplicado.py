def _check_tier_providers(main_provider: str, backend_url: str | None = None) -> None:
    """Check each provider the model tiers use (#1440) before the run."""
    used = []
    for tier in ("quick", "deep"):
        provider = (DEFAULT_CONFIG.get(f"{tier}_think_provider") or main_provider).lower()
        on_main = provider == main_provider.lower()
        if not on_main:
            variable = f"TRADINGAGENTS_{tier.upper()}_THINK_LLM"
            if not os.environ.get(variable):
                raise ValueError(f"The {tier} tier runs on {provider}; set {variable} to one of its models.")
        url = DEFAULT_CONFIG.get(f"{tier}_think_backend_url") or (backend_url if on_main else None)
        try:
            check_endpoint(provider, url)
        except ValueError as exc:
            raise exc from None
        if provider not in used:
            used.append(provider)
    for provider in used:
        ensure_signed_in(provider)
        ensure_api_key(provider)
