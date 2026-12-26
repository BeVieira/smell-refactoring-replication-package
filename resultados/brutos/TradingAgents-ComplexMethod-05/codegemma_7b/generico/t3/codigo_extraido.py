def _check_tier_providers(main_provider: str, backend_url: str | None = None) -> None:
    """
    Checks each provider used by the model tiers before the run.

    Raises an exception if any provider is missing a model or API key.
    """

    used_providers = set()

    for tier in ("quick", "deep"):
        provider = (
            DEFAULT_CONFIG.get(f"{tier}_think_provider") or main_provider
        ).lower()

        if provider != main_provider.lower():
            _check_provider(provider)

        url = (
            DEFAULT_CONFIG.get(f"{tier}_think_backend_url")
            or (backend_url if provider == main_provider.lower() else None)
        )

        try:
            check_endpoint(provider, url)
        except ValueError as exc:
            raise ValueError(f"{exc}") from None

        used_providers.add(provider)

    for provider in used_providers:
        ensure_signed_in(provider)
        ensure_api_key(provider)

def _check_provider(provider: str) -> None:
    variable = f"TRADINGAGENTS_{provider.upper()}_THINK_LLM"
    if not os.environ.get(variable):
        raise ValueError(
            f"The {tier} tier runs on {provider}; set {variable} to one of its models."
        )

    check_model_and_api_key(provider)

def check_model_and_api_key(provider: str) -> None:
    ensure_signed_in(provider)
    ensure_api_key(provider)
