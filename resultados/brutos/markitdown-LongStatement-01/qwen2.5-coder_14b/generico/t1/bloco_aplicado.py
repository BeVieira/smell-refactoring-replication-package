    import base64
    from typing import Any, BinaryIO, Optional

    class OCRResult:
        def __init__(self, text: str, backend_used: str, error: Optional[str] = None):
            self.text = text
            self.backend_used = backend_used
            self.error = error

    class StreamInfo:
        def __init__(self, mimetype: str):
            self.mimetype = mimetype

    class ImageProcessor:
        @staticmethod
        def determine_content_type(image_stream: BinaryIO, stream_info: Optional[StreamInfo]) -> str:
            content_type = stream_info.mimetype if stream_info else None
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

        @staticmethod
        def convert_to_base64(image_stream: BinaryIO, content_type: str) -> str:
            image_stream.seek(0)
            base64_image = base64.b64encode(image_stream.read()).decode("utf-8")
            return f"data:{content_type};base64,{base64_image}"

    class LLMVisionExtractor:
        def __init__(self, client, model, default_prompt):
            self.client = client
            self.model = model
            self.default_prompt = default_prompt

        def extract_text(
            self,
            image_stream: BinaryIO,
            prompt: Optional[str] = None,
            stream_info: Optional[StreamInfo] = None,
            **kwargs: Any,
        ) -> OCRResult:
            if self.client is None:
                return OCRResult(
                    text="",
                    backend_used="llm_vision",
                    error="LLM client not configured",
                )

            try:
                content_type = ImageProcessor.determine_content_type(image_stream, stream_info)
                data_uri = ImageProcessor.convert_to_base64(image_stream, content_type)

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
            except Exception as e:
                return OCRResult(text="", backend_used="llm_vision", error=str(e))
            finally:
                image_stream.seek(0)
