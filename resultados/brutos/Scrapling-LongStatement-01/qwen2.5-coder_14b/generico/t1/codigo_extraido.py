def _common_browser_options(f):
    """Apply Click options for browser fetching."""
    
    def add_options(func):
        decorators = [
            option(
                "--ai-targeted",
                is_flag=True,
                default=False,
                help="Extract only main content and sanitize hidden elements for AI consumption (default: False)",
            ),
            option(
                "--executable-path",
                type=str,
                default=None,
                help="Path to a custom Chromium-compatible browser executable. Falls back to the SCRAPLING_EXECUTABLE_PATH environment variable when not set.",
            ),
            option(
                "--extra-headers",
                "-H",
                multiple=True,
                help='Extra headers in format "Key: Value" (can be used multiple times)',
            ),
            option("--proxy", help='Proxy URL in format "http://username:password@host:port"'),
            option(
                "--real-chrome/--no-real-chrome",
                default=False,
                help="If you have a Chrome browser installed on your device, enable this, and the Fetcher will launch an instance of your browser and use it. (default: False)",
            ),
            option("--locale", default=None, help="Specify user locale. Defaults to the system default locale."),
            option("--wait-selector", help="CSS selector to wait for before proceeding"),
            option(
                "--css-selector",
                "-s",
                help="CSS selector to extract specific content from the page. It returns all matches.",
            ),
            option(
                "--wait",
                type=int,
                default=0,
                help="Additional wait time in milliseconds after page load (default: 0)",
            ),
            option(
                "--timeout",
                type=int,
                default=30000,
                help="Timeout in milliseconds (default: 30000)",
            ),
            option(
                "--pierce-shadow/--no-pierce-shadow",
                default=False,
                help="Include open Shadow DOM content (default: False)",
            ),
            option(
                "--network-idle/--no-network-idle",
                default=False,
                help="Wait for network idle (default: False)",
            ),
            option(
                "--disable-resources/--enable-resources",
                default=False,
                help="Drop unnecessary resources for speed boost (default: False)",
            ),
            option(
                "--headless/--no-headless",
                default=True,
                help="Run browser in headless mode (default: True)",
            ),
            option(
                "--dns-over-https/--no-dns-over-https",
                default=False,
                help="Route DNS through Cloudflare's DoH to prevent DNS leaks when using proxies (default: False)",
            ),
            option(
                "--block-ads/--no-block-ads",
                default=False,
                help="Block requests to known ad and tracker domains (default: False)",
            ),
        ]
        for decorator in decorators:
            func = decorator(func)
        return func

    return add_options(f)
