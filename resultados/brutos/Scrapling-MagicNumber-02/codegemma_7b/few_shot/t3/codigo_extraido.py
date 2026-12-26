    HEAVY_PARCEL_KG = 20
    HEAVY_BASE_FEE = 15.0
    HEAVY_RATE_PER_KM = 0.12
    STANDARD_BASE_FEE = 5.0
    STANDARD_RATE_PER_KM = 0.08
    LONG_DISTANCE_KM = 500
    LONG_DISTANCE_SURCHARGE = 1.25


    async def make_request(
        # ...
        timeout: Annotated[Optional[int | float], Field(description="Timeout in seconds.")] = None,
        # ...
    ) -> ResponseModel:
        """Make an HTTP request without JavaScript. Suitable for low-to-mid protection."""
        normalized_proxy_auth = _normalize_credentials(proxy_auth)
        normalized_auth = _normalize_credentials(auth)

        request_kwargs: Dict[str, Any] = dict(
            # ...
            timeout=timeout or HEAVY_BASE_FEE,  # Refactored line
            # ...
        )
        # ...
