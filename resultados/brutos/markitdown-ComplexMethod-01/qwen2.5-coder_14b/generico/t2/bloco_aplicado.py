import argparse
import sys
from starlette.applications import Starlette
from uvicorn import run as uvicorn_run

def create_starlette_app(mcp, host, debug):
    # Placeholder for actual app creation logic
    return Starlette()

def validate_host_and_port(args):
    if not args.http and (args.host or args.port):
        raise argparse.ArgumentError(None, "Host and port arguments are only valid when using streamable HTTP or SSE transport (see: --http).")

def check_non_localhost_host(args):
    if args.host and args.host not in ("127.0.0.1", "localhost"):
        print(
            "\n"
            "WARNING: The server is being bound to a non-localhost interface "
            f"({args.host}).\n"
            "This exposes the server to other machines on the network or Internet.\n"
            "The server has NO authentication and runs with your user's privileges.\n"
            "Any process or user that can reach this interface can read files and\n"
            "fetch network resources accessible to this user.\n"
            "Only proceed if you understand the security implications.\n",
            file=sys.stderr,
        )

def run_http_server(mcp, args):
    host = args.host if args.host else "127.0.0.1"
    check_non_localhost_host(args)
    starlette_app = create_starlette_app(mcp, host=host, debug=True)
    uvicorn_run(
        starlette_app,
        host=host,
        port=args.port if args.port else 3001,
    )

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

    try:
        validate_host_and_port(args)
    except argparse.ArgumentError as e:
        parser.error(e.message)
        sys.exit(1)

    if use_http:
        run_http_server(mcp, args)
    else:
        mcp.run()
