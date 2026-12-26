def _check_tier_providers(main_provider: str, backend_url: str | None = None) -> None:
    """Check each provider the model tiers use (#1440) before the run."""
    used_providers = []
    for tier in ("quick", "deep"):
        provider = (DEFAULT_CONFIG.get(f"{tier}_think_provider") or main_provider).lower()
        if not _is_on_main_provider(provider, main_provider):
            _check_tier_variable(tier, provider)
        url = _get_tier_url(tier, provider, main_provider, backend_url)
        _check_endpoint(provider, url)
        if provider not in used_providers:
            used_providers.append(provider)
    for provider in used_providers:
        ensure_signed_in(provider)
        ensure_api_key(provider)

def _is_on_main_provider(provider: str, main_provider: str) -> bool:
    return provider == main_provider.lower()

def _check_tier_variable(tier: str, provider: str) -> None:
    variable = f"TRADINGAGENTS_{tier.upper()}_THINK_LLM"
    if not os.environ.get(variable):
        console.print(f"[red]The {tier} tier runs on {provider}; set {variable} to one of its models.[/red]")
        raise typer.Exit(code=1)

def _get_tier_url(tier: str, provider: str, main_provider: str, backend_url: str | None) -> str | None:
    return DEFAULT_CONFIG.get(f"{tier}_think_backend_url") or (backend_url if _is_on_main_provider(provider, main_provider) else None)

def _check_endpoint(provider: str, url: str | None) -> None:
    try:
        check_endpoint(provider, url)
    except ValueError as exc:
        console.print(f"[red]{exc}[/red]")
        raise typer.Exit(code=1) from None
