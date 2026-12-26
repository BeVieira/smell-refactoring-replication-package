    def _extract_form_content(page, markdown_chunks):
        page_content = _extract_form_content_from_words(page)

        if page_content is not None:
            return page_content, True

        text = page.extract_text()
        if text and text.strip():
            markdown_chunks.append(text.strip())
            return None, False

        return None, False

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
        form_page_count = 0
        plain_page_indices: list[int] = []

        with pdfplumber.open(pdf_bytes) as pdf:
            for page_idx, page in enumerate(pdf.pages):
                result, is_form_page = _extract_form_content(page, markdown_chunks)
                if is_form_page:
                    form_page_count += 1
                if result:
                    markdown_chunks.append(result)
                if not is_form_page and page_idx not in plain_page_indices:
                    text = page.extract_text()
                    if text and text.strip():
                        markdown_chunks.append(text.strip())

        if form_page_count == 0:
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
