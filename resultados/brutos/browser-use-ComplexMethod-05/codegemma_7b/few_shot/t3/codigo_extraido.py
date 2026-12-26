def _install_cleanup() -> None:
	"""atexit + SIGTERM + SIGHUP (terminal closed): never leave a billed browser or a running REPL worker behind."""
	if not _atexit_installed:
		_atexit_installed = True
		atexit.register(_stop_all)
	if _signals_installed or threading.current_thread() is not threading.main_thread():
		return
	_signals_installed = True
	signals = (signal.SIGTERM, getattr(signal, 'SIGHUP', None))  # no SIGHUP on Windows
	for sig in signals:
		if sig is not None:
			_handle_signal(sig)

def _handle_signal(sig: signal.Signals) -> None:
	if signal.getsignal(sig) is signal.SIG_DFL:
		signal.signal(sig, _on_signal)
