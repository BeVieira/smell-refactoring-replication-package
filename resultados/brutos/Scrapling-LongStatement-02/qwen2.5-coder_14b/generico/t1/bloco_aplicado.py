    from typing import Any, Dict, Optional
    from pydantic import Annotated, Field
    from json import dumps

    class BrowserSession:
        def __init__(self, session_id: str):
            self.session_id = session_id

        def __enter__(self):
            # Simulate entering a browser session
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            # Simulate exiting a browser session
            pass

        async def evaluate(self, expression: str, arg: Optional[Dict[str, Any]], isolated_context: bool) -> Any:
            # Simulate evaluating JavaScript expression
            return {"result": "evaluated_result"}

    class Browser:
        def __init__(self):
            pass

        def _browser_page(self, session_id: str) -> BrowserSession:
            return BrowserSession(session_id)

    class MyClass:
        def __init__(self):
            self.browser = Browser()

        async def browser_evaluate(
            self,
            session_id: Annotated[str, Field(description="Browser session ID")],
            expression: Annotated[NonEmptyString, Field(description="JavaScript expression or function to invoke.")],
            arg: Annotated[
                Optional[Dict[str, Any]],
                Field(description="JSON object passed to the function; use properties for scalar or array values."),
            ] = None,
            isolated_context: Annotated[
                bool,
                Field(
                    description="False accesses the page's own JS variables; True uses a separate context with the same DOM."
                ),
            ] = True,
        ) -> str:
            with self.browser._browser_page(session_id) as page:
                result = await page.evaluate(expression, arg=arg, isolated_context=isolated_context)
                return dumps(
                    result,
                    ensure_ascii=False,
                    allow_nan=False,
                    separators=(",", ":"),
                )
