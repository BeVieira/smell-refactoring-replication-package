    def __init__(
        self,
        selected_analysts=("market", "social", "news", "fundamentals"),
        debug=False,
        config: dict[str, Any] = None,
        callbacks: list | None = None,
    ):
        self.debug = debug
        self.config = config or DEFAULT_CONFIG
        self.callbacks = callbacks or []

        set_config(self.config)

        extra = {"callbacks": self.callbacks} if self.callbacks else {}
        self.deep_thinking_llm, self.quick_thinking_llm = (
            create_tier_client(self.config, "deep", **extra).get_llm(),
            create_tier_client(self.config, "quick", **extra).get_llm(),
        )

        self.memory_log = TradingMemoryLog(self.config)

        self.conditional_logic = ConditionalLogic(
            max_debate_rounds=self.config["max_debate_rounds"],
            max_risk_discuss_rounds=self.config["max_risk_discuss_rounds"],
        )

        max_tool_rounds, max_recur_limit = self.config["max_tool_rounds"], self.config["max_recur_limit"]
        if 2 * max_tool_rounds + 2 >= max_recur_limit:
            raise ValueError(
                f"max_tool_rounds={max_tool_rounds} needs max_recur_limit above {2 * max_tool_rounds + 2}"
            )

        self.graph_setup = GraphSetup(
            self.quick_thinking_llm,
            self.deep_thinking_llm,
            self.conditional_logic,
            max_tool_rounds,
        )

        self.propagator = Propagator(max_recur_limit=max_recur_limit)
        self.reflector = Reflector(self.quick_thinking_llm)

        self.selected_analysts = tuple(selected_analysts)

        self.workflow, self.graph = self._setup_graph(self.graph_setup, self.selected_analysts)
        self._checkpointer_ctx = None
        self._resuming = False

        def _setup_graph(self, graph_setup, selected_analysts):
            self._memory_step = TradingMemoryLog(self.config)._memory_step
            return graph_setup.setup_graph(selected_analysts, memory_node=self._memory_step), graph_setup.compile()
