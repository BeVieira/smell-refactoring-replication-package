    def convert_response(
        self,
        response: requests.Response,
        *,
        stream_info: Optional[StreamInfo] = None,
        file_extension: Optional[str] = None,  # Deprecated -- use stream_info
        url: Optional[str] = None,  # Deprecated -- use stream_info
        **kwargs: Any,
    ) -> DocumentConverterResult:
        # Extract mimetype and charset from content-type header
        mimetype, charset = _extract_mimetype_charset(response.headers)

        # Extract filename and extension from content-disposition header
        filename, extension = _extract_filename_extension(response.headers)

        # Create an initial guess from headers
        base_guess = StreamInfo(
            mimetype=mimetype,
            charset=charset,
            filename=filename,
            extension=extension,
            url=response.url,
        )

        # Update guess with additional information
        base_guess = _update_guess_with_arguments(base_guess, stream_info, file_extension, url)

        # Read into BytesIO
        buffer = io.BytesIO()
        for chunk in response.iter_content(chunk_size=65536):
            buffer.write(chunk)
        buffer.seek(0)

        # Convert
        guesses = self._get_stream_info_guesses(
            file_stream=buffer, base_guess=base_guess
        )
        return self._convert(file_stream=buffer, stream_info_guesses=guesses, **kwargs)

    # Helper functions for extracting information and updating guess
    def _extract_mimetype_charset(headers):
        mimetype, charset = None, None
        if "content-type" in headers:
            parts = headers["content-type"].split(";")
            mimetype = parts.pop(0).strip()
            for part in parts:
                if part.strip().startswith("charset="):
                    charset = part.split("=")[1].strip()
        return mimetype, charset

    def _extract_filename_extension(headers):
        filename, extension = None, None
        if "content-disposition" in headers:
            filename = _get_content_disposition_filename(headers["content-disposition"])
            if filename is not None:
                _, extension = os.path.splitext(filename)
        return filename, extension

    def _update_guess_with_arguments(base_guess, stream_info, file_extension, url):
        if stream_info is not None:
            base_guess = base_guess.copy_and_update(stream_info)
        if file_extension is not None:
            base_guess = base_guess.copy_and_update(extension=file_extension)
        if url is not None:
            base_guess = base_guess.copy_and_update(url=url)
        return base_guess
