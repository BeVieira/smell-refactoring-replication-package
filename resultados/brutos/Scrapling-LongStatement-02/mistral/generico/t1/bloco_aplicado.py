    from typing import Any, Dict, Optional, Union
    import json
    import marshmallow as ma
    from aiohttp import web
    from jsonschema import validate, ValidationError

    class BrowserEvaluateSchema(ma.Schema):
        class Context:
            session_id = ma.str()
            expression = ma.str()
            arg = ma.RECURSIVE(ma.Schema)
            isolated_context = ma.bool_()

        class Return:
            data = ma.fields.RAW()

        class Meta:
            ordered = True
            unknown = ma.EXCLUDE

        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.add_field("arg", self.Context.arg, required=False)
            self.add_field("isolated_context", self.Context.isolated_context, required=False)
            self.add_field("return", self.Return())

        async def _browser_page(self, session_id: str) -> tuple[web.ClientSession, web.Response]:
            async with web.ClientSession() as session:
                async with session.post("http://localhost:8000/session", json={"id": session_id}) as resp:
                    if resp.status != 200:
                        raise ValueError(f"Failed to create session: {resp.text}")
                    return session, await resp.json()

        async def _validate_args(self, data: dict) -> dict:
            try:
                self.Context().load(data)
            except ValidationError as e:
                raise ValueError(f"Invalid arguments: {e}")
            return data

        async def _dumps(self, data: Any) -> str:
            return json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":"))

        async def browser_evaluate(self, data: dict) -> str:
            data = await self._validate_args(data)
            session_id, page_data = self._browser_page(data["session_id"])
            async with page_data["session"] as page:
                arg = data["arg"] if "arg" in data else None
                result = await page.evaluate(data["expression"], arg=arg, isolated_context=data["isolated_context"])
                return await self._dumps(self.Return().load(result))
