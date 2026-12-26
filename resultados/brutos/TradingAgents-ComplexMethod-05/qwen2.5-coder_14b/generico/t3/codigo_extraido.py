def _check_tier_providers(main_provider: str, backend_url: str | None = None) -> None:
    """Check each provider the model tiers use (#1440) before the run.

    A tier on another provider needs its model from its variable, since the
    model question offers the main provider's models. Each provider a tier uses
    has its endpoint, sign-in and key checked now, prompting for a missing key,
    rather than at its first call, which for the deep tier comes after everything
    else has been paid for; a provider no tier uses needs no key.
    """
    def get_provider_config(tier: str) -> tuple[str, str | None]:
        provider = (DEFAULT_CONFIG.get(f"{tier}_think_provider") or main_provider).lower()
        on_main = provider == main_provider.lower()
        url = DEFAULT_CONFIG.get(f"{tier}_think_backend_url") or (backend_url if on_main else None)
        return provider, url

    def check_provider(provider: str, url: str | None) -> None:
        try:
            check_endpoint(provider, url)
        except ValueError as exc:
            console.print(f"[red]{exc}[/red]")
            raise typer.Exit(code=1) from None

    def check_tier(tier: str) -> None:
        provider, url = get_provider_config(tier)
        if provider != main_provider.lower():
            variable = f"TRADINGAGENTS_{tier.upper()}_THINK_LLM"
            if not os.environ.get(variable):
                console.print(f"[red]The {tier} tier runs on {provider}; set {variable} to one of its models.[/red]")
                raise typer.Exit(code=1)
        check_provider(provider, url)
        used_providers.add(provider)

    def ensure_providers_signed_in_and_have_keys(providers: set[str]) -> None:
        for provider in providers:
            ensure_signed_in(provider)
            ensure_api_key(provider)

    used_providers = set()
    for tier in ("quick", "deep"):
        check_tier(tier)

    ensure_providers_signed_in_and_have_keys(used_providers)
