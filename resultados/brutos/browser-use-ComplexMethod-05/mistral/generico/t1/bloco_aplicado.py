class SignalHandler:
    def __init__(self):
        self._atexit_installed = False
        self._signals_installed = False

    def install(self):
        if not self._atexit_installed:
            self._atexit_installed = True
            atexit.register(self._stop_all)
        if self._signals_installed or threading.current_thread() is not threading.main_thread():
            return
        self._signals_installed = True
        for sig in (signal.SIGTERM, getattr(signal, 'SIGHUP', None)):  # no SIGHUP on Windows
            if sig is not None and signal.getsignal(sig) is signal.SIG_DFL:
                signal.signal(sig, self._on_signal)

    def _on_signal(self, *args, **kwargs):
        pass

    def _stop_all(self):
        pass

_signal_handler = SignalHandler()

def _install_cleanup():
    _signal_handler.install()
