import atexit
import signal
import threading

_atexit_installed = False
_signals_installed = False

def _stop_all() -> None:
    # Implementation of _stop_all
    pass

def _on_signal(signum, frame) -> None:
    # Implementation of _on_signal
    pass

def _install_atexit() -> None:
    global _atexit_installed
    if not _atexit_installed:
        _atexit_installed = True
        atexit.register(_stop_all)

def _install_signals() -> None:
    global _signals_installed
    if _signals_installed or threading.current_thread() is not threading.main_thread():
        return
    
    _signals_installed = True
    for sig in (signal.SIGTERM, getattr(signal, 'SIGHUP', None)):  # no SIGHUP on Windows
        if sig is not None and signal.getsignal(sig) is signal.SIG_DFL:
            signal.signal(sig, _on_signal)

def _install_cleanup() -> None:
    """atexit + SIGTERM + SIGHUP (terminal closed): never leave a billed browser or a running REPL worker behind.
    Signal handlers can only be set on the main thread: called on another one, they are set by the next call on the main
    thread (Browser() calls it too). Leaves a handler the app set alone."""
    _install_atexit()
    _install_signals()
