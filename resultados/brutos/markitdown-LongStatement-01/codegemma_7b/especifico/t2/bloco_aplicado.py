    def extract_text(
        self,
        image_stream: BinaryIO,
        prompt: str | None = None,
        stream_info: StreamInfo | None = None,
        **kwargs: Any,
    ) -> OCRResult:
        """Extract text using LLM vision."""
        if self.client is None:
            return OCRResult(
                text="",
                backend_used="llm_vision",
                error="LLM client not configured",
            )

        try:
            image_stream.seek(0)

            content_type = self._determine_content_type(image_stream, stream_info)

            base64_image = self._encode_image(image_stream, content_type)
            data_uri = self._create_data_uri(base64_image, content_type)

            actual_prompt = prompt or self.default_prompt
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": actual_prompt},
                            self._create_image_message(data_uri),
                        ],
                    }
                ],
            )

            text = response.choices[0].message.content
            return OCRResult(
                text=text.strip() if text else "",
                backend_used="llm_vision",
            )
        except Exception as e:
            return OCRResult(text="", backend_used="llm_vision", error=str(e))
        finally:
            image_stream.seek(0)

    def _determine_content_type(self, image_stream: BinaryIO, stream_info: StreamInfo | None) -> str:
        if stream_info:
            return stream_info.mimetype

        try:
            from PIL import Image

            image_stream.seek(0)
            img = Image.open(image_stream)
            fmt = img.format.lower() if img.format else "png"
            return f"image/{fmt}"
        except Exception:
            return "image/png"

    def _encode_image(self, image_stream: BinaryIO, content_type: str) -> str:
        image_stream.seek(0)
        base64_image = base64.b64encode(image_stream.read()).decode("utf-8")
        return base64_image

    def _create_data_uri(self, base64_image: str, content_type: str) -> str:
        return f"data:{content_type};base64,{base64_image}"

    def _create_image_message(self, data_uri: str) -> dict:
        return {
            "type": "image_url",
            "image_url": {"url": data_uri},
        }
