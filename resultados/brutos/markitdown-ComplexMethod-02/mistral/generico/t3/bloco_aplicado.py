    def convert_response(
        self,
        response: requests.Response,
        *,
        stream_info: Optional[StreamInfo] = None,
        file_extension: Optional[str] = None,  # Deprecated -- use stream_info
        url: Optional[str] = None,  # Deprecated -- use stream_info
        **kwargs: Any,
    ) -> DocumentConverterResult:
        mimetype, charset, filename, extension = None, None, None, None

        if "content-type" in response.headers:
            parts = response.headers["content-type"].split(";")
            mimetype = parts.pop(0).strip()
            for part in parts:
                if part.strip().startswith("charset="):
                    charset = part.split("=")[1].strip()

        if "content-disposition" in response.headers:
            filename = _get_content_disposition_filename(
                response.headers["content-disposition"]
            )
            if filename is not None:
                _, extension = os.path.splitext(filename)

        if filename is None:
            parsed_url = urlparse(response.url)
            _, extension = os.path.splitext(parsed_url.path)
            if len(extension) > 0:
                filename = os.path.basename(parsed_url.path)

        base_guess = StreamInfo(
            mimetype=mimetype, charset=charset, filename=filename, extension=extension, url=response.url
        )

        if stream_info is not None:
            base_guess = base_guess.copy_and_update(stream_info)

        if file_extension is not None:
            base_guess = base_guess.copy_and_update(extension=file_extension)

        if url is not None:
            base_guess = base_guess.copy_and_update(url=url)

        buffer = io.BytesIO()
        for chunk in response.iter_content(chunk_size=65536):
            buffer.write(chunk)
        buffer.seek(0)

        guesses = self._get_stream_info_guesses(file_stream=buffer, base_guess=base_guess)
        return self._convert(file_stream=buffer, stream_info_guesses=guesses, **kwargs)
