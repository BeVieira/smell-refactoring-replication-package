    class Constants:
        MAX_TOOL_ROUNDS_MULTIPLIER = 2
        MAX_RECUR_LIMIT_MULTIPLIER = 3

    def __init__(
        self,
        selected_analysts=("market", "social", "news", "fundamentals"),
        debug=False,
        config: dict[str, Any] = None,
        callbacks: list | None = None,
    ):
        # ... (rest of the code remains the same)

        max_tool_rounds, max_recur_limit = self.config[Constants.MAX_TOOL_ROUNDS_MULTIPLIER] * self.config["max_tool_rounds"], self.config[Constants.MAX_RECUR_LIMIT_MULTIPLIER] * self.config["max_recur_limit"]
        # ... (rest of the code remains the same)
