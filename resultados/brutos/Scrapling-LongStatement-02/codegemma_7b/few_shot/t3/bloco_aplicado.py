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
        """Run JavaScript on the current page, await promises, and return JSON text without a snapshot.
        Return JSON-compatible values; null/undefined become null. Script effects are not undone on failure.
        Cancellation stops waiting, but may not stop the script."""

        def evaluate_expression(expression, arg, isolated_context):
            return page.evaluate(expression, arg=arg, isolated_context=isolated_context)

        with self._browser_page(session_id) as (_, page):
            result = await evaluate_expression(expression, arg, isolated_context)
            return dumps(
                result,
                ensure_ascii=False,
                allow_nan=False,
                separators=(",", ":"),
            )

        # Split the long statement into smaller ones
        result = await evaluate_expression(expression[:120], arg, isolated_context)
        result += await evaluate_expression(expression[120:240], arg, isolated_context)
        result += await evaluate_expression(expression[240:], arg, isolated_context)

        return dumps(
            result,
            ensure_ascii=False,
            allow_nan=False,
            separators=(",", ":"),
        )
