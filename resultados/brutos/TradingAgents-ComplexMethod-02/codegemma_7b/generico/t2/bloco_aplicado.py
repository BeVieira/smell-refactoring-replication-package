import subprocess
import sys

from tradingagents.llm_clients import chatgpt_auth
from tradingagents.utils import console, escape

SIGNED_IN_PROVIDERS = ["chatgpt"]

def ensure_signed_in(provider: str) -> None:
    if provider.lower() not in SIGNED_IN_PROVIDERS:
        return
    try:
        chatgpt_auth.access_token()
    except chatgpt_auth.ChatGPTUnreachable as exc:
        handle_error(exc)
    except chatgpt_auth.ChatGPTAuthError as exc:
        handle_auth_error(exc)
    console.print(f"[green]✓ Using your ChatGPT plan:[/green] {escape(chatgpt_auth.signed_in_as() or '')}")

def handle_error(exc: Exception) -> None:
    console.print(f"[red]{escape(str(exc))}[/red]")
    raise typer.Exit(code=1) from None

def handle_auth_error(exc: chatgpt_auth.ChatGPTAuthError) -> None:
    if not sys.stdin.isatty():
        handle_error(exc)
    console.print(f"\n[yellow]{escape(str(exc))}[/yellow]")
    login = [sys.executable, "-P", "-m", "cli.main", "login", "chatgpt"]
    if subprocess.run(login).returncode != 0:
        handle_error(exc)
