def ensure_signed_in(provider: str) -> None:
    if provider.lower() not in SIGNED_IN_PROVIDERS:
        return

    def handle_exception(exc):
        console.print(f"[red]{escape(str(exc))}[/red]")
        raise typer.Exit(code=1) from None

    def login_chatgpt():
        # -P keeps a cli/ package in the working directory from shadowing ours.
        login = [sys.executable, "-P", "-m", "cli.main", "login", "chatgpt"]
        return subprocess.run(login)

    try:
        from tradingagents.llm_clients import chatgpt_auth
        chatgpt_auth.access_token()
    except (chatgpt_auth.ChatGPTUnreachable, chatgpt_auth.ChatGPTAuthError) as exc:
        handle_exception(exc)

    except Exception as exc:
        handle_exception(exc)

    if login_chatgpt().returncode != 0:
        handle_exception("Failed to sign in to ChatGPT")

    console.print(f"[green]✓ Using your ChatGPT plan:[/green] {escape(chatgpt_auth.signed_in_as() or '')}")
