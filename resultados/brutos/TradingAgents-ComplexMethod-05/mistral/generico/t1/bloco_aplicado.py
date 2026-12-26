from typing import List
import os
from pathlib import Path
from urllib.parse import urlparse

def _get_config(tier: str) -> dict:
    return {k.lower(): v for k, v in DEFAULT_CONFIG.items() if k.startswith(f"{tier}_")}

def _check_endpoint(provider: str, url: str) -> None:
    try:
        urlparse(url)
    except ValueError as exc:
        raise ValueError(f"Invalid URL for provider {provider}: {exc}")

def _check_tier_providers(main_provider: str, backend_url: str | None = None) -> None:
    used_providers = set()
    for tier in ("quick", "deep"):
        provider = _get_provider(tier, main_provider)
        if provider == main_provider:
            url = backend_url if backend_url else _get_config(tier).get("think_backend_url")
        else:
            url = None
            variable = f"TRADINGAGENTS_{tier.upper()}_THINK_LLM"
            if not os.environ.get(variable):
                console.print(f"[red]The {tier} tier runs on {provider}; set {variable} to one of its models.[/red]")
                raise typer.Exit(code=1)
        _check_endpoint(provider, url)
        used_providers.add(provider)
    for provider in used_providers:
        ensure_signed_in(provider)
        ensure_api_key(provider)

def _get_provider(tier: str, main_provider: str) -> str:
    config = _get_config(tier)
    return (config.get("think_provider") or main_provider).lower()
