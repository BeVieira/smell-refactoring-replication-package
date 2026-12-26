    from base64 import b64encode
    from io import BytesIO
    from PIL import Image
    from typing import Any, Optional

    class StreamInfo:
        def __init__(self, mimetype: str):
            self.mimetype = mimetype

    class OCRResult:
        pass

    def get_content_type(image_stream: BinaryIO, stream_info: Optional[StreamInfo] = None) -> str:
        if stream_info:
            return stream_info.mimetype

        try:
            img = Image.open(image_stream)
            fmt = img.format.lower() if img.format else "png"
            return f"image/{fmt}"
        except Exception:
            return "image/png"

    def extract_text(
        self,
        image_stream: BinaryIO,
        prompt: str = None,
        stream_info: Optional[StreamInfo] = None,
        **kwargs: Any,
    ) -> OCRResult:
        if not self.client:
            return OCRResult(
                text="",
                backend_used="llm_vision",
                error="LLM client not configured",
            )

        content_type = get_content_type(image_stream, stream_info)

        image_stream = BytesIO(image_stream.read())
        image_stream.seek(0)
        base64_image = b64encode(image_stream.getvalue()).decode("utf-8")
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
                            "type": "image",
                            "image": {"data_uri": data_uri},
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
