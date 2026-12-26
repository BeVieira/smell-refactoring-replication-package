def _common_browser_options(f):
    def _option(name, arg=None, **kwargs):
        kwargs.setdefault('help', '')
        decorators.append(kwargs)

        if arg:
            _option(f'{name} {arg}', **kwargs)

    decorators = []

    _option(
        "--ai-targeted",
        is_flag=True,
        default=False,
        help="Extract only main content and sanitize hidden elements for AI consumption (default: False)",
    )

    _option(
        "--executable-path",
        type=str,
        default=None,
        help="Path to a custom Chromium-compatible browser executable. Falls back to the SCRAPLING_EXECUTABLE_PATH environment variable when not set.",
    )

    _option(
        "--extra-headers",
        '-H',
        multiple=True,
        help='Extra headers in format "Key: Value" (can be used multiple times)',
    )

    _option("--proxy", help='Proxy URL in format "http://username:password@host:port"')

    _option(
        "--real-chrome/--no-real-chrome",
        default=False,
        help="If you have a Chrome browser installed on your device, enable this, and the Fetcher will launch an instance of your browser and use it. (default: False)",
    )

    _option("--locale", default=None, help="Specify user locale. Defaults to the system default locale.")

    _option("--wait-selector", help="CSS selector to wait for before proceeding")

    _option(
        "--css-selector",
        '-s',
        help="CSS selector to extract specific content from the page. It returns all matches.",
    )

    _option(
        "--wait",
        type=int,
        default=0,
        help="Additional wait time in milliseconds after page load (default: 0)",
    )

    _option(
        "--timeout",
        type=int,
        default=30000,
        help="Timeout in milliseconds (default: 30000)",
    )

    _option(
        "--pierce-shadow/--no-pierce-shadow",
        default=False,
        help="Include open Shadow DOM content (default: False)",
    )

    _option(
        "--network-idle/--no-network-idle",
        default=False,
        help="Wait for network idle (default: False)",
    )

    _option(
        "--disable-resources/--enable-resources",
        default=False,
        help="Drop unnecessary resources for speed boost (default: False)",
    )

    _option(
        "--headless/--no-headless",
        default=True,
        help="Run browser in headless mode (default: True)",
    )

    _option(
        "--dns-over-https/--no-dns-over-https",
        default=False,
        help="Route DNS through Cloudflare's DoH to prevent DNS leaks when using proxies (default: False)",
    )

    _option(
        "--block-ads/--no-block-ads",
        default=False,
        help="Block requests to known ad and tracker domains (default: False)",
    )

    for decorator in decorators:
        f = decorator(f)
    return f
