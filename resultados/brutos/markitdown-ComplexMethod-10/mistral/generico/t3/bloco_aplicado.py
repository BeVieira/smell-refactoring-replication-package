    def _handle_exception():
        pdf_bytes.seek(0)
        markdown = pdfminer.high_level.extract_text(pdf_bytes)
        return markdown

    def convert(
        self,
        file_stream: BinaryIO,
        stream_info: StreamInfo,
        **kwargs: Any,
    ) -> DocumentConverterResult:
        if _dependency_exc_info is not None:
            raise MissingDependencyException(
                MISSING_DEPENDENCY_MESSAGE.format(
                    converter=type(self).__name__,
                    extension=".pdf",
                    feature="pdf",
                )
            ) from _dependency_exc_info[1].with_traceback(
                _dependency_exc_info[2]
            )  # type: ignore[union-attr]

        assert isinstance(file_stream, io.IOBase)

        pdf_bytes = io.BytesIO(file_stream.read())

        try:
            with pdfplumber.open(pdf_bytes) as pdf:
                markdown_chunks, form_page_count, plain_page_indices = [], 0, []
                for page_idx, page in enumerate(pdf.pages):
                    markdown_chunk = _extract_form_content_from_words(page)
                    if markdown_chunk is not None:
                        if markdown_chunk.strip():
                            markdown_chunks.append(markdown_chunk)
                            form_page_count += 1
                    else:
                        plain_page_indices.append(page_idx)
                        text = page.extract_text()
                        if text and text.strip():
                            markdown_chunks.append(text.strip())

                    page.close()

                if form_page_count == 0:
                    markdown = pdfminer.high_level.extract_text(pdf_bytes)
                else:
                    markdown = "\n\n".join(markdown_chunks).strip()

        except Exception:
            pdf_bytes.seek(0)
            markdown = _handle_exception()

        markdown = _merge_partial_numbering_lines(markdown)

        return DocumentConverterResult(markdown=markdown)
