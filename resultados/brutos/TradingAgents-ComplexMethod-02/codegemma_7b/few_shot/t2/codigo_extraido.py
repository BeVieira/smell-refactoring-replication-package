def ensure_signed_in(provider: str) -> None:
    """Make sure a plan provider's sign-in works before the run."""
    if provider.lower() not in SIGNED_IN_PROVIDERS:
        return

    try:
        chatgpt_auth.access_token()
    except chatgpt_auth.ChatGPTUnreachable as exc:
        raise typer.Exit(code=1) from exc
    except chatgpt_auth.ChatGPTAuthError as exc:
        if not sys.stdin.isatty():
            raise typer.Exit(code=1) from exc
        login_chatgpt()

    console.print(f"[green]✓ Using your ChatGPT plan:[/green] {escape(chatgpt_auth.signed_in_as() or '')}")

def login_chatgpt():
    login = [sys.executable, "-P", "-m", "cli.main", "login", "chatgpt"]
    if subprocess.run(login).returncode != 0:
        raise typer.Exit(code=1) from None
