def ensure_signed_in(provider: str) -> None:
    if provider.lower() not in SIGNED_IN_PROVIDERS:
        return

    def _check_auth() -> None:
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

    def _login_chatgpt() -> None:
        login = [sys.executable, "-P", "-m", "cli.main", "login", "chatgpt"]
        subprocess.run(login)

    if not chatgpt_auth.is_signed_in():
        _check_auth()
        if chatgpt_auth.is_signed_in():
            console.print(f"[green]✓ Using your ChatGPT plan:[/green] {escape(chatgpt_auth.signed_in_as() or '')}")
        else:
            _login_chatgpt()
            _check_auth()
