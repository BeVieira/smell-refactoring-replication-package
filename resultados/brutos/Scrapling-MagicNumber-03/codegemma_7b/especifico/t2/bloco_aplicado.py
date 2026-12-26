    async def browser_fetch_once(
        self,
        # ... (same parameters as before)
    ) -> ResponseModel:
        """Fetch a page with a stealth browser and JavaScript rendering."""
        TIMEOUT_CONSTANT = 30000  # Define a constant for the timeout value

        async with AsyncStealthySession(
            wait=wait,
            proxy=proxy,
            locale=locale,
            timeout=TIMEOUT_CONSTANT,  # Use the constant here
            cookies=cookies,
            headless=headless,
            # ... (remaining parameters as before)
        ) as session:
            page = await session.fetch(url)

        return _translate_response(page, extraction_type, css_selector, main_content_only)
