    import io
    import os
    from typing import Any, Optional
    from urllib.parse import urlparse

    class DocumentConverter:
        def convert_response(
            self,
            response: requests.Response,
            *,
            stream_info: Optional[StreamInfo] = None,
            file_extension: Optional[str] = None,  # Deprecated -- use stream_info
            url: Optional[str] = None,  # Deprecated -- use stream_info
            **kwargs: Any,
        ) -> DocumentConverterResult:
            mimetype, charset = self._extract_content_type_info(response.headers)
            filename, extension = self._extract_content_disposition_info(response.headers)
            if filename is None:
                filename, extension = self._extract_filename_from_url(response.url)

            base_guess = StreamInfo(
                mimetype=mimetype,
                charset=charset,
                filename=filename,
                extension=extension,
                url=response.url,
            )

            base_guess = self._update_base_guess(base_guess, stream_info, file_extension, url)

            buffer = self._read_response_to_buffer(response)
            guesses = self._get_stream_info_guesses(file_stream=buffer, base_guess=base_guess)
            return self._convert(file_stream=buffer, stream_info_guesses=guesses, **kwargs)

        def _extract_content_type_info(self, headers: dict) -> tuple[Optional[str], Optional[str]]:
            mimetype = None
            charset = None
            if "content-type" in headers:
                parts = headers["content-type"].split(";")
                mimetype = parts.pop(0).strip()
                for part in parts:
                    if part.strip().startswith("charset="):
                        _charset = part.split("=")[1].strip()
                        if len(_charset) > 0:
                            charset = _charset
            return mimetype, charset

        def _extract_content_disposition_info(self, headers: dict) -> tuple[Optional[str], Optional[str]]:
            filename = None
            extension = None
            if "content-disposition" in headers:
                filename = _get_content_disposition_filename(headers["content-disposition"])
                if filename is not None:
                    _, _extension = os.path.splitext(filename)
                    if len(_extension) > 0:
                        extension = _extension
            return filename, extension

        def _extract_filename_from_url(self, url: str) -> tuple[Optional[str], Optional[str]]:
            parsed_url = urlparse(url)
            _, _extension = os.path.splitext(parsed_url.path)
            if len(_extension) > 0:
                filename = os.path.basename(parsed_url.path)
                extension = _extension
            else:
                filename = None
                extension = None
            return filename, extension

        def _update_base_guess(
            self,
            base_guess: StreamInfo,
            stream_info: Optional[StreamInfo],
            file_extension: Optional[str],
            url: Optional[str],
        ) -> StreamInfo:
            if stream_info is not None:
                base_guess = base_guess.copy_and_update(stream_info)
            if file_extension is not None:
                base_guess = base_guess.copy_and_update(extension=file_extension)
            if url is not None:
                base_guess = base_guess.copy_and_update(url=url)
            return base_guess

        def _read_response_to_buffer(self, response: requests.Response) -> io.BytesIO:
            buffer = io.BytesIO()
            for chunk in response.iter_content(chunk_size=65536):
                buffer.write(chunk)
            buffer.seek(0)
            return buffer
