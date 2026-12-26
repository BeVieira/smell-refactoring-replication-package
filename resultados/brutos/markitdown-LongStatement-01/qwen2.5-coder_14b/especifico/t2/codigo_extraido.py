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

            image_stream.seek(0)
            base64_image = base64.b64encode(image_stream.read()).decode("utf-8")
            data_uri = self._create_data_uri(content_type, base64_image)

            actual_prompt = prompt or self.default_prompt
            response = self._create_llm_request(data_uri, actual_prompt)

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
        content_type: str | None = None
        if stream_info:
            content_type = stream_info.mimetype

        if not content_type:
            try:
                from PIL import Image

                image_stream.seek(0)
                img = Image.open(image_stream)
                fmt = img.format.lower() if img.format else "png"
                content_type = f"image/{fmt}"
            except Exception:
                content_type = "image/png"

        return content_type

    def _create_data_uri(self, content_type: str, base64_image: str) -> str:
        return f"data:{content_type};base64,{base64_image}"

    def _create_llm_request(self, data_uri: str, actual_prompt: str) -> Any:
        return self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "user",
                    "content": self._create_message_content(actual_prompt, data_uri),
                }
            ],
        )

    def _create_message_content(self, actual_prompt: str, data_uri: str) -> list:
        return [
            {"type": "text", "text": actual_prompt},
            {
                "type": "image_url",
                "image_url": {"url": data_uri},
            },
        ]
