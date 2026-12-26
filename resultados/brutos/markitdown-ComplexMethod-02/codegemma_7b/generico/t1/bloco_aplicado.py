    from typing import Optional, Any
    import requests
    import io
    import os
    from urllib.parse import urlparse

    class DocumentConverterResult:
        pass

    class StreamInfo:
        pass

    def _get_content_disposition_filename(content_disposition: str) -> Optional[str]:
        pass

    class DocumentConverter:
        def convert_response(
            self,
            response: requests.Response,
            *,
            stream_info: Optional[StreamInfo] = None,
            **kwargs: Any,
        ) -> DocumentConverterResult:
            # Extract mimetype and charset from content-type header
            mimetype = None
            charset = None
            if "content-type" in response.headers:
                parts = response.headers["content-type"].split(";")
                mimetype = parts.pop(0).strip()
                for part in parts:
                    if part.strip().startswith("charset="):
                        charset = part.split("=")[1].strip()

            # Extract filename and extension from content-disposition header
            filename = None
            extension = None
            if "content-disposition" in response.headers:
                filename = _get_content_disposition_filename(
                    response.headers["content-disposition"]
                )
                if filename is not None:
                    _, extension = os.path.splitext(filename)

            # Extract filename and extension from url if not available from content-disposition header
            if filename is None:
                parsed_url = urlparse(response.url)
                _, extension = os.path.splitext(parsed_url.path)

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
            guesses = self._get_stream_info_guesses(
                file_stream=buffer, base_guess=base_guess
            )
            return self._convert(file_stream=buffer, stream_info_guesses=guesses, **kwargs)
