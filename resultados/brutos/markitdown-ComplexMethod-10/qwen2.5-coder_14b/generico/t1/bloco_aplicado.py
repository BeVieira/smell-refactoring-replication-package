    import io
    from typing import Any, BinaryIO, List

    class DocumentConverterResult:
        def __init__(self, markdown: str):
            self.markdown = markdown

    def _extract_form_content_from_words(page):
        # Placeholder for the actual implementation
        pass

    def _merge_partial_numbering_lines(markdown: str) -> str:
        # Placeholder for the actual implementation
        pass

    class MissingDependencyException(Exception):
        pass

    MISSING_DEPENDENCY_MESSAGE = "Missing dependency for {converter} to handle {extension} files for {feature} feature."

    _dependency_exc_info = None

    class PDFConverter:
        def convert(
            self,
            file_stream: BinaryIO,
            stream_info: Any,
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
                markdown_chunks: List[str] = []
                form_page_count = 0
                plain_page_indices: List[int] = []

                with pdfplumber.open(pdf_bytes) as pdf:
                    for page_idx, page in enumerate(pdf.pages):
                        page_content = _extract_form_content_from_words(page)

                        if page_content is not None:
                            form_page_count += 1
                            if page_content.strip():
                                markdown_chunks.append(page_content)
                        else:
                            plain_page_indices.append(page_idx)
                            text = page.extract_text()
                            if text and text.strip():
                                markdown_chunks.append(text.strip())

                        page.close()

                if form_page_count == 0:
                    pdf_bytes.seek(0)
                    markdown = pdfminer.high_level.extract_text(pdf_bytes)
                else:
                    markdown = "\n\n".join(markdown_chunks).strip()

            except Exception:
                pdf_bytes.seek(0)
                markdown = pdfminer.high_level.extract_text(pdf_bytes)

            if not markdown:
                pdf_bytes.seek(0)
                markdown = pdfminer.high_level.extract_text(pdf_bytes)

            markdown = _merge_partial_numbering_lines(markdown)

            return DocumentConverterResult(markdown=markdown)
