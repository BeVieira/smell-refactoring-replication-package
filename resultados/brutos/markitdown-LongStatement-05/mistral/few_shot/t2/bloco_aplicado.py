    def convert_uri(
            self,
            uri: str,
            *,
            stream_info: Optional[StreamInfo] = None,
            file_extension: Optional[str] = None,
            mock_url: Optional[str] = None,
            **kwargs: Any,
        ) -> DocumentConverterResult:
            uri = uri.strip()
            scheme = uri.lower().split(':')[0]

            if len(uri) > 120:
                uri = uri[:120] + "..."

            if scheme == "file":
                netloc, path = file_uri_to_path(uri)
                if netloc and netloc != "localhost":
                    raise ValueError(
                        f"Unsupported file URI: {uri}. Netloc must be empty or localhost."
                    )
                return self.convert_local(
                    path,
                    stream_info=stream_info,
                    file_extension=file_extension,
                    url=mock_url,
                    **kwargs,
                )

            if scheme == "data":
                mimetype, attributes, data = parse_data_uri(uri)

                base_guess = StreamInfo(
                    mimetype=mimetype,
                    charset=attributes.get("charset"),
                )
                if stream_info is not None:
                    base_guess = base_guess.copy_and_update(stream_info)

                return self.convert_stream(
                    io.BytesIO(data),
                    stream_info=base_guess,
                    file_extension=file_extension,
                    url=mock_url,
                    **kwargs,
                )

            if scheme in ("http", "https"):
                response = self._requests_session.get(uri, stream=True)
                response.raise_for_status()
                return self.convert_response(
                    response,
                    stream_info=stream_info,
                    file_extension=file_extension,
                    url=mock_url,
                    **kwargs,
                )

            raise ValueError(
                f"Unsupported URI scheme: {scheme}. Supported schemes are: file:, data:, http:, https:"
            )
