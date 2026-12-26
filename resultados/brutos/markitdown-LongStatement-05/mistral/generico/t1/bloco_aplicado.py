    from urllib.parse import urlparse
    from io import BytesIO
    from urllib.error import HTTPError
    import requests
    from typing import Optional, Any, Dict

    class StreamInfo:
        def __init__(self, mimetype: str, charset: str = None):
            self.mimetype = mimetype
            self.charset = charset

        def copy_and_update(self, other: 'StreamInfo') -> 'StreamInfo':
            result = self.__class__(__dict__)
            result.update(__dict__)
            return result

    def file_uri_to_path(uri: str) -> tuple[str, str]:
        netloc, path, _, _ = urlparse(uri)
        if netloc and netloc != "localhost":
            raise ValueError(
                f"Unsupported file URI: {uri}. Netloc must be empty or localhost."
            )
        return "", path

    def parse_data_uri(uri: str) -> tuple[str, Dict[str, str], bytes]:
        base64_index = uri.find(",base64")
        mimetype, attributes, data = uri[:base64_index], {}, {}
        for key, value in dict(map(lambda x: x.split("="), uri[base64_index + len(",base64") + 1:].split(";"))).items():
            attributes[key] = value
        data = base64_decode(data["data"])
        return mimetype, attributes, data

    def base64_decode(data: str) -> bytes:
        import base64
        return base64.b64decode(data)

    def convert_uri(
        self,
        uri: str,
        *,
        stream_info: Optional[StreamInfo] = None,
        mock_url: Optional[str] = None,
        **kwargs: Any,
    ) -> DocumentConverterResult:
        uri = uri.strip()
        scheme = urlparse(uri).scheme.lower()

        if scheme == "file":
            netloc, path = file_uri_to_path(uri)
            return self.convert_local(
                path,
                stream_info=stream_info,
                file_extension=None,  # Deprecated -- use stream_info
                url=mock_url,
                **kwargs,
            )
        elif scheme == "data":
            mimetype, attributes, data = parse_data_uri(uri)
            base_guess = StreamInfo(mimetype=mimetype, charset=attributes.get("charset"))
            if stream_info is not None:
                base_guess = base_guess.copy_and_update(stream_info)
            return self.convert_stream(
                io.BytesIO(data),
                stream_info=base_guess,
                file_extension=None,  # Deprecated -- use stream_info
                url=mock_url,
                **kwargs,
            )
        elif scheme in ("http", "https"):
            try:
                response = self._requests_session.get(uri, stream=True)
                response.raise_for_status()
            except HTTPError as e:
                raise ValueError(f"HTTP error occurred: {e}")
            return self.convert_response(
                response,
                stream_info=stream_info,
                file_extension=None,  # Deprecated -- use stream_info
                url=mock_url,
                **kwargs,
            )
        else:
            raise ValueError(
                f"Unsupported URI scheme: {uri.split(':')[0]}. Supported schemes are: file:, data:, http:, https:"
            )
