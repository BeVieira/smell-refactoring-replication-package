    class TradingAgentsGraph:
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

            self.deep_thinking_llm = create_tier_client(self.config, "deep", callbacks=self.callbacks).get_llm()
            self.quick_thinking_llm = create_tier_client(self.config, "quick", callbacks=self.callbacks).get_llm()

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

            self.propagator = Propagator(
                max_recur_limit=max_recur_limit,
            )
            self.reflector = Reflector(self.quick_thinking_llm)

            self.selected_analysts = tuple(selected_analysts)

            self.workflow = self.graph_setup.setup_graph(selected_analysts, memory_node=self._memory_step)
            self.graph = self.workflow.compile()
            self._checkpointer_ctx = None
            self._resuming = False
