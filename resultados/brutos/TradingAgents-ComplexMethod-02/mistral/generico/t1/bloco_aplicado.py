import sys
from typing import NoReturn
import console
from tradingagents.llm_clients import chatgpt_auth, ChatGPTUnreachable, ChatGPTAuthError
import subprocess
import escape

SIGNED_IN_PROVIDERS = {"chatgpt"}

def ensure_signed_in(provider: str) -> NoReturn:
    if provider.lower() not in SIGNED_IN_PROVIDERS:
        return

    try:
        access_token = chatgpt_auth.access_token()
    except (ChatGPTUnreachable, ChatGPTAuthError) as exc:
        console.print(f"[red]{escape(str(exc))}[/red]")
        raise typer.Exit(code=1)

    console.print(f"[green]✓ Using your ChatGPT plan:[/green] {escape(chatgpt_auth.signed_in_as() or '')}")

    if not chatgpt_auth.is_authenticated():
        login = [sys.executable, "-P", "-m", "cli.main", "login", "chatgpt"]
        subprocess.run(login)
        access_token = chatgpt_auth.access_token()

        if not chatgpt_auth.is_authenticated():
            console.print(f"\n[red]Failed to authenticate with ChatGPT.[/red]")
            raise typer.Exit(code=1)

    chatgpt_auth.set_access_token(access_token)
