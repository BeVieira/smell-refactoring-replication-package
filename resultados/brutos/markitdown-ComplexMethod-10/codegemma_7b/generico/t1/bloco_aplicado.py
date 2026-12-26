    import io
    import pdfplumber
    import pdfminer.high_level

    class DocumentConverter:
        def convert(
            self,
            file_stream: BinaryIO,
            stream_info: StreamInfo,
            **kwargs: Any,
        ) -> DocumentConverterResult:
            try:
                pdf_bytes = io.BytesIO(file_stream.read())
                markdown_chunks = []

                with pdfplumber.open(pdf_bytes) as pdf:
                    for page in pdf.pages:
                        page_content = _extract_form_content_from_words(page)
                        if page_content:
                            markdown_chunks.append(page_content.strip())
                        else:
                            text = page.extract_text()
                            if text:
                                markdown_chunks.append(text.strip())
                        page.close()

                markdown = "\n\n".join(markdown_chunks).strip()

            except Exception:
                pdf_bytes.seek(0)
                markdown = pdfminer.high_level.extract_text(pdf_bytes)

            if not markdown:
                pdf_bytes.seek(0)
                markdown = pdfminer.high_level.extract_text(pdf_bytes)

            markdown = _merge_partial_numbering_lines(markdown)

            return DocumentConverterResult(markdown=markdown)
