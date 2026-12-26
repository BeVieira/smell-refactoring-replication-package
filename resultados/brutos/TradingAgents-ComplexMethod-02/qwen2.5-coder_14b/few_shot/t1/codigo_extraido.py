def ensure_signed_in(provider: str) -> None:
    """Make sure a plan provider's sign-in works before the run, offering to sign in now.

    Signing in runs as its own process (``tradingagents login chatgpt``), so its
    read of a pasted address ends with it and never takes a later answer."""
    if provider.lower() not in SIGNED_IN_PROVIDERS:
        return
    from tradingagents.llm_clients import chatgpt_auth  # the one signed-in provider

    try:
        chatgpt_auth.access_token()
    except chatgpt_auth.ChatGPTUnreachable as exc:
        _handle_unreachable(exc)
    except chatgpt_auth.ChatGPTAuthError as exc:
        if not sys.stdin.isatty():
            _handle_auth_error(exc)
        else:
            _handle_auth_error_with_prompt(exc)
    console.print(f"[green]✓ Using your ChatGPT plan:[/green] {escape(chatgpt_auth.signed_in_as() or '')}")

def _handle_unreachable(exc):
    console.print(f"[red]{escape(str(exc))}[/red]")
    raise typer.Exit(code=1) from None

def _handle_auth_error(exc):
    console.print(f"[red]{escape(str(exc))}[/red]")
    raise typer.Exit(code=1) from None

def _handle_auth_error_with_prompt(exc):
    console.print(f"\n[yellow]{escape(str(exc))}[/yellow]")
    # -P keeps a cli/ package in the working directory from shadowing ours.
    login = [sys.executable, "-P", "-m", "cli.main", "login", "chatgpt"]
    if subprocess.run(login).returncode != 0:
        raise typer.Exit(code=1) from None
