def ensure_signed_in(provider: str) -> None:
    """Make sure a plan provider's sign-in works before the run."""
    if provider.lower() not in SIGNED_IN_PROVIDERS:
        return
    check_chatgpt_auth()
    console.print(f"[green]✓ Using your ChatGPT plan:[/green] {escape(chatgpt_auth.signed_in_as() or '')}")

def check_chatgpt_auth():
    try:
        chatgpt_auth.access_token()
    except chatgpt_auth.ChatGPTUnreachable as exc:
        handle_chatgpt_error(exc)
    except chatgpt_auth.ChatGPTAuthError as exc:
        handle_chatgpt_error(exc, interactive=True)

def handle_chatgpt_error(exc: Exception, interactive: bool = False):
    console.print(f"[red]{escape(str(exc))}[/red]")
    if interactive and not sys.stdin.isatty():
        raise typer.Exit(code=1) from None
    login = [sys.executable, "-P", "-m", "cli.main", "login", "chatgpt"]
    if subprocess.run(login).returncode != 0:
        raise typer.Exit(code=1) from None
