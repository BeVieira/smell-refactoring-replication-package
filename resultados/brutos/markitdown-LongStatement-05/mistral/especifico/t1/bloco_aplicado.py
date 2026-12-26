    def convert_uri(
            self,
            uri: str,
            *,
            stream_info: Optional[StreamInfo] = None,
            file_extension: Optional[str] = None,  # Deprecated -- use stream_info
            mock_url: Optional[str] = None,
            **kwargs: Any,
        ) -> DocumentConverterResult:
            uri = uri.strip()
            scheme = scheme_from_uri(uri)

            if scheme == "file":
                path = path_from_file_uri(uri)
                self._validate_file_uri(path)
                return self.convert_local(
                    path,
                    stream_info=stream_info,
                    file_extension=file_extension,
                    url=mock_url,
                    **kwargs,
                )
            elif scheme == "data":
                mimetype, attributes, data = parse_data_uri(uri)
                base_guess = base_guess_from_data_uri(mimetype, attributes)
                if stream_info is not None:
                    base_guess = base_guess.update(stream_info)
                return self.convert_stream(
                    io.BytesIO(data),
                    stream_info=base_guess,
                    file_extension=file_extension,
                    url=mock_url,
                    **kwargs,
                )
            elif scheme in ("http", "https"):
                response = self._requests_session.get(uri, stream=True)
                response.raise_for_status()
                return self.convert_response(
                    response,
                    stream_info=stream_info,
                    file_extension=file_extension,
                    url=mock_url,
                    **kwargs,
                )
            else:
                raise ValueError(
                    f"Unsupported URI scheme: {uri.split(':')[0]}. Supported schemes are: file:, data:, http:, https:"
                )

    def scheme_from_uri(uri: str) -> str:
        return uriparse(uri).scheme.lower()

    def path_from_file_uri(uri: str) -> str:
        return urlparse(uri).path

    def base_guess_from_data_uri(mimetype: str, attributes: dict) -> StreamInfo:
        return StreamInfo(
            mimetype=mimetype,
            charset=attributes.get("charset"),
        )

    def _validate_file_uri(self, path: str):
            netloc, _ = urlparse(path)
            if netloc and netloc != "localhost":
                raise ValueError(
                    f"Unsupported file URI: {path}. Netloc must be empty or localhost."
                )
