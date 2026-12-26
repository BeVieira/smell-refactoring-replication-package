import sys
import subprocess
from typing import List

def ensure_signed_in(provider: str) -> None:
    """Make sure a plan provider's sign-in works before the run, offering to sign in now.

    Signing in runs as its own process (``tradingagents login chatgpt``), so its
    read of a pasted address ends with it and never takes a later answer."""
    if provider.lower() not in SIGNED_IN_PROVIDERS:
        return

    from tradingagents.llm_clients import chatgpt_auth  # the one signed-in provider

    try:
        access_token = chatgpt_auth.access_token()
    except chatgpt_auth.ChatGPTUnreachable as exc:
        handle_unreachable(exc)
    except chatgpt_auth.ChatGPTAuthError as exc:
        handle_auth_error(exc)

    console.print(f"[green]✓ Using your ChatGPT plan:[/green] {escape(chatgpt_auth.signed_in_as() or '')}")

def handle_unreachable(exc: Exception) -> None:
    console.print(f"[red]{escape(str(exc))}[/red]")
    raise typer.Exit(code=1) from None

def handle_auth_error(exc: Exception) -> None:
    if not sys.stdin.isatty():
        console.print(f"[red]{escape(str(exc))}[/red]")
        raise typer.Exit(code=1) from None
    console.print(f"\n[yellow]{escape(str(exc))}[/yellow]")
    login_command = build_login_command()
    if run_login_command(login_command) != 0:
        raise typer.Exit(code=1) from None

def build_login_command() -> List[str]:
    return [sys.executable, "-P", "-m", "cli.main", "login", "chatgpt"]

def run_login_command(command: List[str]) -> int:
    result = subprocess.run(command)
    return result.returncode
