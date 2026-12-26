    HTTP_REQUEST_TIMEOUT = 30

    # ... (rest of the code remains the same)

    async def session_make_request(
        # ... (rest of the arguments remain the same)
    ):
        # ... (rest of the code remains the same)
        request_kwargs = {
            # ... (rest of the request_kwargs remains the same)
            "timeout": HTTP_REQUEST_TIMEOUT,
            # ... (rest of the request_kwargs remains the same)
        }
        # ... (rest of the code remains the same)
