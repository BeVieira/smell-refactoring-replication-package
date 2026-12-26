    def _check_dependency():
        if _dependency_exc_info is not None:
            raise MissingDependencyException(
                MISSING_DEPENDENCY_MESSAGE.format(
                    converter=type(__name__).__name__,
                    extension=".pdf",
                    feature="pdf",
                )
            ) from _dependency_exc_info[1].with_traceback(_dependency_exc_info[2])

    def _read_file_stream_to_bytes_io(file_stream: BinaryIO) -> io.BytesIO:
        pdf_bytes = io.BytesIO(file_stream.read())
        return pdf_bytes

    def _extract_markdown(
        pdf_bytes: io.BytesIO,
        pdf_plumber_extract: Callable[[int, pdfplumber.pages.PDFPage], str],
        pdf_miner_extract: Callable[[io.BytesIO], str],
    ) -> str:
        markdown_chunks: list[str] = []
        form_page_count = 0
        plain_page_indices: list[int] = []

        with pdfplumber.open(pdf_bytes) as pdf:
            for page_idx, page in enumerate(pdf.pages):
                page_content = pdf_plumber_extract(page_idx, page)
                if page_content is not None:
                    form_page_count += 1
                    if page_content.strip():
                        markdown_chunks.append(page_content)
                else:
                    plain_page_indices.append(page_idx)

        if form_page_count == 0:
            pdf_bytes.seek(0)
            markdown = pdf_miner_extract(pdf_bytes)
        else:
            markdown = "\n\n".join(markdown_chunks).strip()

        return markdown

    def convert(
        self,
        file_stream: BinaryIO,
        stream_info: StreamInfo,
        **kwargs: Any,
    ) -> DocumentConverterResult:
        _check_dependency()

        pdf_bytes = _read_file_stream_to_bytes_io(file_stream)

        markdown = _extract_markdown(
            pdf_bytes,
            lambda page_idx, page: _extract_form_content_from_words(page) or "",
            lambda pdf_bytes: pdfminer.high_level.extract_text(pdf_bytes),
        )

        markdown = _merge_partial_numbering_lines(markdown)

        return DocumentConverterResult(markdown=markdown)
