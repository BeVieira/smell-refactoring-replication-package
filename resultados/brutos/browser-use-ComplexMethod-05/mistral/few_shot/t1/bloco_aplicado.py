def _install_cleanup() -> None:
    global _atexit_installed, _signals_installed
    if not _atexit_installed:
        _atexit_installed = True
        atexit.register(_stop_all)

    if _signals_installed or threading.current_thread() is not threading.main_thread():
        return

    _signals_installed = True
    for sig in (signal.SIGTERM, getattr(signal, 'SIGHUP', None)):
        if sig is not None and signal.getsignal(sig) is signal.SIG_DFL:
            signal.signal(sig, _on_signal)

def _on_signal(sig, frame):
    pass
