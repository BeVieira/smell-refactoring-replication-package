    def convert(
        self,
        file_stream: BinaryIO,
        stream_info: StreamInfo,
        **kwargs: Any,
    ) -> DocumentConverterResult:
        try:
            pdf_bytes = io.BytesIO(file_stream.read())
            markdown = _extract_form_content(pdf_bytes)
            if not markdown:
                pdf_bytes.seek(0)
                markdown = pdfminer.high_level.extract_text(pdf_bytes)
            markdown = _merge_partial_numbering_lines(markdown)
            return DocumentConverterResult(markdown=markdown)
        except Exception:
            pdf_bytes.seek(0)
            markdown = pdfminer.high_level.extract_text(pdf_bytes)
            return DocumentConverterResult(markdown=markdown)

    def _extract_form_content(pdf_bytes: io.BytesIO) -> str:
        with pdfplumber.open(pdf_bytes) as pdf:
            markdown_chunks: list[str] = []
            form_page_count = 0

            for page in pdf.pages:
                page_content = _extract_form_content_from_words(page)

                if page_content is not None:
                    form_page_count += 1
                    if page_content.strip():
                        markdown_chunks.append(page_content)

                page.close()

            if form_page_count == 0:
                raise Exception("No form-style content found in PDF.")

            return "\n\n".join(markdown_chunks).strip()
