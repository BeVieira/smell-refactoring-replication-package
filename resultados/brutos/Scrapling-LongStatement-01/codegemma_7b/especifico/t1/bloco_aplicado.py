def _common_browser_options(f):
    """Apply Click options for browser fetching."""

    def decorator(func):
        def wrapper(*args, **kwargs):
            # Extract options from the function arguments
            options = [
                option("--ai-targeted", is_flag=True, default=False, help="..."),
                # ... (remaining options)
            ]

            # Apply each option to the function
            for option in options:
                func = option(func)

            return func(*args, **kwargs)

        return wrapper

    # Apply the decorator to the function
    f = decorator(f)

    return f
