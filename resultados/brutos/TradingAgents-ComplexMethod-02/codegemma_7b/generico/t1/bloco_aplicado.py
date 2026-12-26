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
        console.print(f"[red]{escape(str(exc))}[/red]")
        raise typer.Exit(code=1) from None
    except chatgpt_auth.ChatGPTAuthError as exc:
        if not sys.stdin.isatty():
            console.print(f"[red]{escape(str(exc))}[/red]")
            raise typer.Exit(code=1) from None
        console.print(f"\n[yellow]{escape(str(exc))}[/yellow]")
        login = [sys.executable, "-P", "-m", "cli.main", "login", "chatgpt"]
        if subprocess.run(login).returncode != 0:
            raise typer.Exit(code=1) from None
    console.print(f"[green]✓ Using your ChatGPT plan:[/green] {escape(chatgpt_auth.signed_in_as() or '')}")
