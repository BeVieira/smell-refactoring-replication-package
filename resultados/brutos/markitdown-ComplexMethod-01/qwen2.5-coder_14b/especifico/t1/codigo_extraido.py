def main():
    import argparse
    import sys

    def parse_arguments():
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
        return parser.parse_args()

    def validate_arguments(args):
        use_http = args.http or args.sse
        if not use_http and (args.host or args.port):
            parser.error(
                "Host and port arguments are only valid when using streamable HTTP or SSE transport (see: --http)."
            )
            sys.exit(1)
        return use_http

    def handle_http(args):
        host = args.host if args.host else "127.0.0.1"
        if args.host and args.host not in ("127.0.0.1", "localhost"):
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
        starlette_app = create_starlette_app(mcp, host=host, debug=True)
        uvicorn.run(
            starlette_app,
            host=host,
            port=args.port if args.port else 3001,
        )

    args = parse_arguments()
    use_http = validate_arguments(args)

    if use_http:
        handle_http(args)
    else:
        mcp.run()
