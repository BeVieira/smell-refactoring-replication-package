from argparse import ArgumentParser, ArgumentTypeError
from typing import Optional
import sys
from urllib.parse import urlparse

def main():
    parser = ArgumentParser(description="Run a MarkItDown MCP server")

    http_group = parser.add_mutually_exclusive_group(required=False)
    http_group.add_argument(
        "--http", action="store_true", help="Run the server with Streamable HTTP and SSE transport (default: False)"
    )
    http_group.add_argument(
        "--sse",
        action="store_true",
        help="(Deprecated) An alias for --http (default: False)",
    )

    parser.add_argument(
        "--host", default="127.0.0.1", help="Host to bind to (default: 127.0.0.1)"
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

    if use_http:
        host = validate_host(args.host)
        starlette_app = create_starlette_app(mcp, host=host, debug=True)
        uvicorn.run(
            starlette_app,
            host=host,
            port=args.port if args.port else 3001,
        )
    else:
        mcp.run()

def validate_host(host: Optional[str]) -> str:
    if host:
        parsed_host = urlparse(host)
        if parsed_host.netloc not in ("127.0.0.1", "localhost"):
            print(
                "\n"
                "WARNING: The server is being bound to a non-localhost interface "
                f"({host}).\n"
                "This exposes the server to other machines on the network or Internet.\n"
                "The server has NO authentication and runs with your user's privileges.\n"
                "Any process or user that can reach this interface can read files and\n"
                "fetch network resources accessible to this user.\n"
                "Only proceed if you understand the security implications.\n",
                file=sys.stderr,
            )
    return host
