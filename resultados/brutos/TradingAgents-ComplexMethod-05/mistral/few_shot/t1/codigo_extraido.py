def _check_tier_providers(main_provider: str, backend_url: str | None = None) -> None:
    used_providers = set()
    for tier in ("quick", "deep"):
        provider = (DEFAULT_CONFIG.get(f"{tier}_think_provider") or main_provider).lower()
        on_main = provider == main_provider.lower()
        if not on_main:
            _check_variable(tier, provider)
        _check_endpoint(provider, url := DEFAULT_CONFIG.get(f"{tier}_think_backend_url") or (backend_url if on_main else None))
        used_providers.add(provider)
    _check_signed_in(used_providers)
    _check_api_key(used_providers)

def _check_variable(tier: str, provider: str) -> None:
    variable = f"TRADINGAGENTS_{tier.upper()}_THINK_LLM"
    if not os.environ.get(variable):
        console.print(f"[red]The {tier} tier runs on {provider}; set {variable} to one of its models.[/red]")
        raise typer.Exit(code=1)

def _check_endpoint(provider: str, url: str | None) -> None:
    if url is None:
        return
    try:
        check_endpoint(provider, url)
    except ValueError as exc:
        console.print(f"[red]{exc}[/red]")
        raise typer.Exit(code=1) from None

def _check_signed_in(providers: set[str]) -> None:
    for provider in providers:
        ensure_signed_in(provider)

def _check_api_key(providers: set[str]) -> None:
    for provider in providers:
        ensure_api_key(provider)
