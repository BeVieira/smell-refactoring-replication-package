    from typing import List

    class MyClass:
        def _get_message(self, actual_prompt: str, data_uri: str) -> List[dict]:
            return [
                {"role": "user", "content": [{"type": "text", "text": actual_prompt}]},
                {
                    "type": "image_url",
                    "image_url": {"url": data_uri},
                },
            ]

        def _get_response(self, data_uri: str, actual_prompt: str):
            messages = self._get_message(actual_prompt, data_uri)
            try:
                response = self.client.chat.completions.create(
                    model=self.model, messages=messages
                )
                return response
            except Exception as e:
                raise e
