    def extract_text(
        self,
        image_stream: BinaryIO,
        prompt: str | None = None,
        stream_info: StreamInfo | None = None,
        **kwargs: Any,
    ) -> OCRResult:
        if self.client is None:
            return OCRResult(
                text="",
                backend_used="llm_vision",
                error="LLM client not configured",
            )

        image_stream.seek(0)

        content_type = self._get_content_type(stream_info)

        base64_image = self._encode_image(image_stream, content_type)
        data_uri = self._create_data_uri(content_type, base64_image)

        actual_prompt = prompt or self.default_prompt
        response = self._get_response(data_uri, actual_prompt)

        text = response.choose_first_message_content()
        return OCRResult(
            text=text.strip() if text else "",
            backend_used="llm_vision",
        )

    def _get_content_type(self, stream_info):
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

    def _encode_image(self, image_stream, content_type):
        image_stream.seek(0)
        return base64.b64encode(image_stream.read()).decode("utf-8")

    def _create_data_uri(self, content_type, base64_image):
        return f"data:{content_type};base64,{base64_image}"

    def _get_response(self, data_uri, actual_prompt):
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": actual_prompt},
                            {
                                "type": "image_url",
                                "image_url": {"url": data_uri},
                            },
                        ],
                    }
                ],
            )
            return response
        except Exception as e:
            raise e

    def choose_first_message_content(self):
        return self.choices[0].message.content
