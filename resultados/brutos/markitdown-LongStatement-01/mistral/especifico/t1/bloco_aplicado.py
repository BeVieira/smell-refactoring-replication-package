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

            content_type = get_content_type(stream_info)

            base64_image = base64_encode_and_decode(image_stream.read())
            data_uri = f"data:{content_type};base64,{base64_image}"

            actual_prompt = prompt or self.default_prompt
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

            text = response.choices[0].message.content
            return OCRResult(
                text=text.strip() if text else "",
                backend_used="llm_vision",
            )

    def get_content_type(stream_info: StreamInfo) -> str | None:
        if stream_info:
            return stream_info.mimetype

        try:
            from PIL import Image

            img = Image.open(io.BytesIO(stream_info.data))
            fmt = img.format.lower() if img.format else "png"
            return f"image/{fmt}"
        except Exception:
            return "image/png"

    def base64_encode_and_decode(data: bytes) -> str:
        return base64.b64encode(data).decode("utf-8")
