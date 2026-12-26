def _install_cleanup():
    _atexit_installed, _signals_installed = _check_and_set_flags()

    if not _atexit_installed:
        _atexit_installed = True
        atexit.register(_stop_all)

    if _signals_installed or threading.current_thread() is not threading.main_thread():
        return

    _signals_installed = _set_signals()

def _check_and_set_flags() -> tuple:
    return (True, False) if _atexit_installed else (_atexit_installed, False)

def _set_signals() -> bool:
    for sig in (signal.SIGTERM, getattr(signal, 'SIGHUP', None)):
        if sig is not None and signal.getsignal(sig) is signal.SIG_DFL:
            signal.signal(sig, _on_signal)
            return True
    return False
