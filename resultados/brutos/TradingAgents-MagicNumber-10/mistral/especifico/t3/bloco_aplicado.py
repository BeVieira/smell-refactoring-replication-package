def TIMEOUT_SECONDS(default=600):
    return default

def sign_in(say: Callable[[str], None] = print,
            read_line: Callable[[], str] = input,
            timeout_seconds: float = TIMEOUT_SECONDS(),
            port: int = DEFAULT_PORT) -> str:

    def _read_pasted():
        try:
            while not callback.received.is_set():
                if not callback.accept(read_line()) and not callback.received.is_set():
                    say("That is not the address this sign-in ends on; paste the whole address.")
        except (EOFError, OSError):
            return

    def function_body():
        data = _read()
        # ... (rest of the original function body)

        threading.Thread(target=_read_pasted, args=(timeout_seconds,), daemon=True).start()
        # ... (rest of the original function body)

    function_body()
