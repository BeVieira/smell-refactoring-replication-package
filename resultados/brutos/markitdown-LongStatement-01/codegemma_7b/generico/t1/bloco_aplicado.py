    from io import BufferedReader
    from typing import BinaryIO

    class LLMVisionExtractor:
        def extract_text(
            self,
            image_stream: BinaryIO,
            prompt: str | None = None,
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
                reader = BufferedReader(image_stream)
                base64_image = base64.b64encode(reader.read()).decode("utf-8")
                reader.seek(0)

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
                                    "image_url": {"url": f"data:image/png;base64,{base64_image}"},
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
            except Exception as e:
                return OCRResult(text="", backend_used="llm_vision", error=str(e))
