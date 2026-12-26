def _check_tier_providers(main_provider: str, backend_url: str | None = None) -> None:
    """Check each provider the model tiers use (#1440) before the run.

    A tier on another provider needs its model from its variable, since the
    model question offers the main provider's models. Each provider a tier uses
    has its endpoint, sign-in and key checked now, prompting for a missing key,
    rather than at its first call, which for the deep tier comes after everything
    else has been paid for; a provider no tier uses needs no key.
    """
    used_providers = _get_used_providers(main_provider)
    _check_providers_endpoint(used_providers, backend_url)
    _ensure_sign_in_and_api_key(used_providers)


def _get_used_providers(main_provider: str) -> list[str]:
    used = []
    for tier in ("quick", "deep"):
        provider = (DEFAULT_CONFIG.get(f"{tier}_think_provider") or main_provider).lower()
        if provider not in used:
            used.append(provider)
    return used


def _check_providers_endpoint(providers: list[str], backend_url: str | None) -> None:
    for provider in providers:
        url = DEFAULT_CONFIG.get(f"{tier}_think_backend_url") or (backend_url if provider == main_provider.lower() else None)
        _check_provider_endpoint(provider, url)


def _ensure_sign_in_and_api_key(providers: list[str]) -> None:
    for provider in providers:
        ensure_signed_in(provider)
        ensure_api_key(provider)


def _check_provider_endpoint(provider: str, url: str | None) -> None:
    try:
        check_endpoint(provider, url)
    except ValueError as exc:
        console.print(f"[red]{exc}[/red]")
        raise typer.Exit(code=1) from None
