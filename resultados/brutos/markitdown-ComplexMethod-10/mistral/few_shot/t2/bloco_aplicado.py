    def _extract_form_content_and_plain_pages(page, markdown_chunks):
        result, is_form_page = _extract_form_content(page, markdown_chunks)
        if is_form_page:
            return page, result, True

        text = page.extract_text()
        if text and text.strip():
            markdown_chunks.append(text.strip())
            return None, text.strip(), False
        return None, None, False

    def _process_pages(pdf, markdown_chunks):
        for page, content, is_form_page in _extract_form_content_and_plain_pages(pdf.pages, markdown_chunks):
            if content:
                markdown_chunks.append(content)
            if not is_form_page:
                markdown_chunks.append(page.extract_text().strip() if page.extract_text() else "")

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

        markdown_chunks: list[str] = []

        with pdfplumber.open(pdf_bytes) as pdf:
            _process_pages(pdf, markdown_chunks)

        if not markdown_chunks:
            pdf_bytes.seek(0)
            markdown = pdfminer.high_level.extract_text(pdf_bytes)
        else:
            markdown = "\n\n".join(markdown_chunks).strip()

        # Fallback if still empty
        if not markdown:
            pdf_bytes.seek(0)
            markdown = pdfminer.high_level.extract_text(pdf_bytes)

        # Post-process to merge MasterFormat-style partial numbering with following text
        markdown = _merge_partial_numbering_lines(markdown)

        return DocumentConverterResult(markdown=markdown)
