def _check_tier_providers(main_provider: str, backend_url: str | None = None) -> None:
    used_providers = set()
    for tier in ("quick", "deep"):
        provider = (DEFAULT_CONFIG.get(f"{tier}_think_provider") or main_provider).lower()
        on_main = provider == main_provider.lower()
        check_tier_model(tier, provider, on_main)
        check_tier_endpoint(tier, provider)
        if not on_main:
            check_tier_variable(tier, provider)
        used_providers.add(provider)
    check_signed_in(used_providers)
    check_api_key(used_providers)

def check_tier_model(tier: str, provider: str, on_main: bool) -> None:
    variable = f"TRADINGAGENTS_{tier.upper()}_THINK_LLM"
    if not os.environ.get(variable) and not on_main:
        console.print(f"[red]The {tier} tier runs on {provider}; set {variable} to one of its models.[/red]")
        raise typer.Exit(code=1)

def check_tier_endpoint(tier: str, provider: str) -> None:
    url = DEFAULT_CONFIG.get(f"{tier}_think_backend_url") or (backend_url if provider == main_provider.lower() else None)
    try:
        check_endpoint(provider, url)
    except ValueError as exc:
        console.print(f"[red]{exc}[/red]")
        raise typer.Exit(code=1) from None

def check_tier_variable(tier: str, provider: str) -> None:
    console.print(f"[yellow]The {tier} tier runs on {provider}; ensure {f'TRADINGAGENTS_{tier.upper()}_THINK_LLM'}\n is set to one of its models.[/yellow]")

def check_signed_in(providers: set[str]) -> None:
    for provider in providers:
        ensure_signed_in(provider)

def check_api_key(providers: set[str]) -> None:
    for provider in providers:
        ensure_api_key(provider)
