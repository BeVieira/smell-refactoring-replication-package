    def convert_response(
        self,
        response: requests.Response,
        *,
        stream_info: Optional[StreamInfo] = None,
        **kwargs: Any,
    ) -> DocumentConverterResult:
        # Extract mimetype and charset from content-type header
        mimetype, charset = _extract_mimetype_charset(response.headers)

        # Extract filename and extension from content-disposition header
        filename, extension = _extract_filename_extension(response.headers)

        # Extract filename and extension from url if not available from headers
        if filename is None:
            filename, extension = _extract_filename_extension_from_url(response.url)

        # Create initial guess based on extracted information
        base_guess = StreamInfo(
            mimetype=mimetype,
            charset=charset,
            filename=filename,
            extension=extension,
            url=response.url,
        )

        # Update guess with additional information from arguments
        if stream_info is not None:
            base_guess = base_guess.copy_and_update(stream_info)

        # Read response content into BytesIO
        buffer = io.BytesIO()
        for chunk in response.iter_content(chunk_size=65536):
            buffer.write(chunk)
        buffer.seek(0)

        # Convert using stream information guesses
        guesses = self._get_stream_info_guesses(file_stream=buffer, base_guess=base_guess)
        return self._convert(file_stream=buffer, stream_info_guesses=guesses, **kwargs)

    # Helper functions for extracting information from headers and url
    def _extract_mimetype_charset(headers):
        mimetype = None
        charset = None
        if "content-type" in headers:
            parts = headers["content-type"].split(";")
            mimetype = parts.pop(0).strip()
            for part in parts:
                if part.strip().startswith("charset="):
                    charset = part.split("=")[1].strip()
        return mimetype, charset

    def _extract_filename_extension(headers):
        filename = None
        extension = None
        if "content-disposition" in headers:
            filename = _get_content_disposition_filename(headers["content-disposition"])
            if filename is not None:
                _, extension = os.path.splitext(filename)
        return filename, extension

    def _extract_filename_extension_from_url(url):
        parsed_url = urlparse(url)
        filename, extension = os.path.splitext(parsed_url.path)
        return filename, extension
