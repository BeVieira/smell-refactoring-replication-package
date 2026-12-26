def _common_browser_options(f):
    """Apply Click options for browser fetching."""

    def decorator(option):
        def wrapper(*args, **kwargs):
            return f(*args, **kwargs)

        return wrapper

    options = [
        decorator(
            option(
                "--ai-targeted",
                is_flag=True,
                default=False,
                help="Extract only main content and sanitize hidden elements for AI consumption (default: False)",
            )
        ),
        decorator(
            option(
                "--executable-path",
                type=str,
                default=None,
                help="Path to a custom Chromium-compatible browser executable. Falls back to the SCRAPLING_EXECUTABLE_PATH environment variable when not set.",
            )
        ),
        # ... remaining options
    ]

    for option in options:
        f = option(f)

    return f
