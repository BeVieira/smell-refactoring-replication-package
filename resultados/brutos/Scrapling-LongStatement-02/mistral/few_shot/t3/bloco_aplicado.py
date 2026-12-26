    def _evaluate_helper(page, expression, arg=None, isolated_context=True):
        return dumps(
            page.evaluate(
                expression,
                arg=arg,
                isolated_context=isolated_context,
                call_on_new_context=True,
            ),
            ensure_ascii=False,
            allow_nan=False,
            separators=(",", ":"),
        )

        def browser_evaluate(
                self,
                session_id: Annotated[str, Field(description="Browser session ID")],
                expression: Annotated[NonEmptyString, Field(description="JavaScript expression or function to invoke.")],
                arg: Annotated[
                    Optional[Dict[str, Any]],
                    Field(
                        description="JSON object passed to the function; use properties for scalar or array values."
                    ),
                ] = None,
                isolated_context: Annotated[
                    bool,
                    Field(
                        description="False accesses the page's own JS variables; True uses a separate context with the same DOM."
                    ),
                ] = True,
            ):
                with self._browser_page(session_id) as (_, page):
                    return _evaluate_helper(page, expression, arg, isolated_context)
