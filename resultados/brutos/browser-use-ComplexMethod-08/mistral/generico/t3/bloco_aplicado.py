	async def _start_refactored(self) -> None:
	    check_loop()
	    await self.close()
	    self.state.mkdir(parents=True, exist_ok=True)
	    self.loop = asyncio.get_running_loop()
	    token = secrets.token_hex(32)

	    async def _on_connect(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
	        connected = asyncio.get_running_loop().create_future()
	        async def _handle_connection() -> None:
	            try:
	                line = await reader.readline()
	            except Exception:
	                line = b''
	            if not connected.done() and hmac.compare_digest(line.strip(), token.encode()):
	                connected.set_result((reader, writer))
	            else:
	                writer.close()
	        _handle_connection()
	        return connected

	    server = await asyncio.start_server(_on_connect, '127.0.0.1', 0, limit=STREAM_LIMIT)
	    port = server.sockets[0].getsockname()[1]
	    env = worker_env(self.env)
	    env.update(BH_TAB_MARKER='0', BU_STATE_DIR=str(self.state), BU_REPL_PORT=str(port), BU_REPL_TOKEN=token)
	    env.update(BH_REQUIRE_EXISTING_DAEMON='1', BU_CDP_WS='ws://127.0.0.1:9/browser-use-owns-the-browser')
	    env['BH_AGENT_WORKSPACE'] = str(self.state / 'agent-workspace')
	    env['BU_REPL_PARENT_PID'] = str(os.getpid())
	    env['BH_TELEMETRY'] = '0'
	    env['BU_MODEL_CODE'] = '1'
	    env.update(PYTHONUTF8='1', PYTHONIOENCODING='utf-8')
	    if self.mode == 'ultrafast':
	        env['BU_MODE'] = 'ultrafast'
	    if self.highlight_actions:
	        env['BU_HIGHLIGHT_ACTIONS'] = '1'
	    log = open(self.state / 'worker.log', 'ab')
	    try:
	        self.proc = subprocess.Popen(
	            [sys.executable, '-P', '-m', 'browser_use.repl.worker'],
	            cwd=self.workspace,
	            stdin=subprocess.DEVNULL,
	            stdout=log,
	            stderr=log,
	            env=env,
	            **{
	                'creationflags': subprocess.CREATE_NEW_PROCESS_GROUP
	                if sys.platform == 'win32'
	                else {'start_new_session': True}
	            },
	        )
	        self.job = _job_for(self.proc.pid)
	        _WORKERS[self.proc.pid] = self.job
	        self._reaper = weakref.finalize(self, _end_worker, self.proc.pid, self.job)
	        self._reaper.atexit = False
	        from browser_use.browser.browser import _install_cleanup
	        _install_cleanup()
	        exited = asyncio.ensure_future(_exited(self.proc))
	        try:
	            connected = await asyncio.wait_for(_on_connect.result(), timeout=60)
	        finally:
	            exited.cancel()
	        if connected is asyncio.Future():
	            raise RuntimeError(f'REPL worker failed to start; see {self.state / "worker.log"}')
	        self.reader, self.writer = connected
	        init = {'secrets': self.secrets, 'search': self.search is not None, 'downloads': self.downloads is not None}
	        self.writer.write(json.dumps(init).encode() + b'\n')
	        await self.writer.drain()
	        if not await asyncio.wait_for(self.reader.readline(), 60):
	            raise ConnectionError('worker exited')
	    except BaseException as e:
	        await self.close()
	        if isinstance(e, (TimeoutError, ConnectionError)):
	            raise RuntimeError(f'REPL worker failed to start; see {self.state / "worker.log"}') from e
	        raise
	    finally:
	        log.close()
	        server.close()
