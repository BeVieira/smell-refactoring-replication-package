import argparse
import sys

import uvicorn

from markitdown.mcp import MCP
from markitdown.starlette_app import create_starlette_app

def run_server(use_http: bool, host: str, port: int):
    if use_http:
        starlette_app = create_starlette_app(MCP(), host=host, debug=True)
        uvicorn.run(
            starlette_app,
            host=host,
            port=port,
        )
    else:
        MCP().run()

def main():
    parser = argparse.ArgumentParser(description="Run a MarkItDown MCP server")

    parser.add_argument("--http", action="store_true", help="Use HTTP transport")
    parser.add_argument("--host", default="127.0.0.1", help="Host to bind to")
    parser.add_argument("--port", type=int, default=3001, help="Port to listen on")

    args = parser.parse_args()

    run_server(args.http, args.host, args.port)

