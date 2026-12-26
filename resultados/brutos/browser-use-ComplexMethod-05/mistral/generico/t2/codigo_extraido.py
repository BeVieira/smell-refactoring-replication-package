class SignalHandler:
    def __init__(self):
        self._atexit_installed = False
        self._signals_installed = False

    def _check_and_install(self, func, *signals):
        if not self._atexit_installed:
            self._atexit_installed = True
            atexit.register(self._stop_all)
        if self._signals_installed or threading.current_thread() is not threading.main_thread():
            return
        self._signals_installed = True
        for sig in signals:
            func(sig)

    def install(self):
        self._check_and_install(signal.signal, (signal.SIGTERM, getattr(signal, 'SIGHUP', None)))

    def _on_signal(self, *args, **kwargs):
        pass

    def _stop_all(self):
        pass

_signal_handler = SignalHandler()

def _install_cleanup():
    _signal_handler.install()
