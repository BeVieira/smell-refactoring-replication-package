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
            response = self._send_chat_completion(actual_prompt, data_uri)

            text = response.choices[0].message.content
            return OCRResult(
                text=text.strip() if text else "",
                backend_used="llm_vision",
            )
        except Exception as e:
            return OCRResult(text="", backend_used="llm_vision", error=str(e))
        finally:
            image_stream.seek(0)

    def _send_chat_completion(self, prompt: str, data_uri: str) -> ChatCompletion:
        return self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        self._create_image_message(data_uri),
                    ],
                }
            ],
        )
