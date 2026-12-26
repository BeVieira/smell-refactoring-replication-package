def _check_tier_providers(main_provider: str, backend_url: str | None = None) -> None:
    """Check each provider the model tiers use (#1440) before the run."""
    used = []
    for tier in ("quick", "deep"):
        _check_tier_provider(tier, main_provider, backend_url)
    for provider in used:
        ensure_signed_in(provider)
        ensure_api_key(provider)

def _check_tier_provider(tier: str, main_provider: str, backend_url: str | None) -> None:
    provider = (DEFAULT_CONFIG.get(f"{tier}_think_provider") or main_provider).lower()
    on_main = provider == main_provider.lower()
    if not on_main:
        _check_variable(tier, provider)
    _check_endpoint(tier, provider, backend_url)
    if provider not in used:
        used.append(provider)

def _check_variable(tier: str, provider: str) -> None:
    variable = f"TRADINGAGENTS_{tier.upper()}_THINK_LLM"
    if not os.environ.get(variable):
        console.print(f"[red]The {tier} tier runs on {provider}; set {variable} to one of its models.[/red]")
        raise typer.Exit(code=1)

def _check_endpoint(tier: str, provider: str, backend_url: str | None) -> None:
    url = DEFAULT_CONFIG.get(f"{tier}_think_backend_url") or (backend_url if on_main else None)
    try:
        check_endpoint(provider, url)
    except ValueError as exc:
        console.print(f"[red]{exc}[/red]")
        raise typer.Exit(code=1) from None
