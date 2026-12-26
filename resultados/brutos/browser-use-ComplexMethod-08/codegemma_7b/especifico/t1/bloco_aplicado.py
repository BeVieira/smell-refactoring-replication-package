	async def _start(self) -> None:
	    self.state.mkdir(parents=True, exist_ok=True)
	    self.loop = asyncio.get_running_loop()
	    token = secrets.token_hex(32)
	    connected: asyncio.Future = asyncio.get_running_loop().create_future()

	    async def on_connect(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
	        try:
	            line = await asyncio.wait_for(reader.readline(), 10)
	        except Exception:  # - a stray client
	            line = b''
	        if not connected.done() and hmac.compare_digest(line.strip(), token.encode()):
	            connected.set_result((reader, writer))
	        else:
	            writer.close()

	    server = await asyncio.start_server(on_connect, '127.0.0.1', 0, limit=STREAM_LIMIT)
	    port = server.sockets[0].getsockname()[1]
	    env = worker_env(self.env)
	    env.update(BH_TAB_MARKER='0', BU_STATE_DIR=str(self.state), BU_REPL_PORT=str(port), BU_REPL_TOKEN=token)
	    # ... (remaining code)
