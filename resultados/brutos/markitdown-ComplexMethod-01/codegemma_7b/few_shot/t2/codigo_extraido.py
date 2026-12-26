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

    parser.add_argument(
        "--http",
        action="store_true",
        help="Run the server with Streamable HTTP and SSE transport rather than STDIO (default: False)",
    )
    parser.add_argument(
        "--sse",
        action="store_true",
        help="(Deprecated) An alias for --http (default: False)",
    )
    parser.add_argument(
        "--host", default=None, help="Host to bind to (default: 127.0.0.1)"
    )
    parser.add_argument(
        "--port", type=int, default=None, help="Port to listen on (default: 3001)"
    )
    args = parser.parse_args()

    use_http = args.http or args.sse

    if not use_http and (args.host or args.port):
        parser.error(
            "Host and port arguments are only valid when using streamable HTTP or SSE transport (see: --http)."
        )
        sys.exit(1)

    run_server(use_http, args.host or "127.0.0.1", args.port or 3001)

