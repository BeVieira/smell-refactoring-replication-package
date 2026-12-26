from typing import Callable, Any
from click import Option, option

def _common_browser_options():
    options = [
        Option(
            "--ai-targeted",
            is_flag=True,
            default=False,
            help="Extract only main content and sanitize hidden elements for AI consumption (default: False)",
        ),
        Option(
            "--executable-path",
            type=str,
            default=None,
            help="Path to a custom Chromium-compatible browser executable. Falls back to the SCRAPLING_EXECUTABLE_PATH environment variable when not set.",
        ),
        Option(
            "--extra-headers",
            "-H",
            multiple=True,
            help='Extra headers in format "Key: Value" (can be used multiple times)',
        ),
        Option("--proxy", help='Proxy URL in format "http://username:password@host:port"'),
        Option(
            "--real-chrome/--no-real-chrome",
            default=False,
            help="If you have a Chrome browser installed on your device, enable this, and the Fetcher will launch an instance of your browser and use it. (default: False)",
        ),
        Option("--locale", default=None, help="Specify user locale. Defaults to the system default locale."),
        Option("--wait-selector", help="CSS selector to wait for before proceeding"),
        Option(
            "--css-selector",
            "-s",
            help="CSS selector to extract specific content from the page. It returns all matches.",
        ),
        Option(
            "--wait",
            type=int,
            default=0,
            help="Additional wait time in milliseconds after page load (default: 0)",
        ),
        Option(
            "--timeout",
            type=int,
            default=30000,
            help="Timeout in milliseconds (default: 30000)",
        ),
        Option(
            "--pierce-shadow/--no-pierce-shadow",
            default=False,
            help="Include open Shadow DOM content (default: False)",
        ),
        Option(
            "--network-idle/--no-network-idle",
            default=False,
            help="Wait for network idle (default: False)",
        ),
        Option(
            "--disable-resources/--enable-resources",
            default=False,
            help="Drop unnecessary resources for speed boost (default: False)",
        ),
        Option(
            "--headless/--no-headless",
            default=True,
            help="Run browser in headless mode (default: True)",
        ),
        Option(
            "--dns-over-https/--no-dns-over-https",
            default=False,
            help="Route DNS through Cloudflare's DoH to prevent DNS leaks when using proxies (default: False)",
        ),
        Option(
            "--block-ads/--no-block-ads",
            default=False,
            help="Block requests to known ad and tracker domains (default: False)",
        ),
    ]

    def _wrap_function(f: Callable) -> Callable:
        def _wrapped(*args, **kwargs):
            for option in options:
                kwargs[option.name] = option.process_value(kwargs.get(option.name))
            return f(*args, **kwargs)
        return _wrapped

    def _wrapper(f: Callable) -> Callable:
        return _wrap_function(f)

    return _wrapper
