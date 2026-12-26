    ANALYSTS_PER_TOOL_ROUND = 2


    class TradingAgent:
        def __init__(
            self,
            selected_analysts=("market", "social", "news", "fundamentals"),
            debug=False,
            config: dict[str, Any] = None,
            callbacks: list | None = None,
        ):
            """Initialize the trading agents graph and components.

            Args:
                selected_analysts: List of analyst types to include
                debug: Whether to run in debug mode
                config: Configuration dictionary. If None, uses default config
                callbacks: Optional list of callback handlers (e.g., for tracking LLM/tool stats)
            """
            self.debug = debug
            self.config = config or DEFAULT_CONFIG
            self.callbacks = callbacks or []

            set_config(self.config)

            os.makedirs(self.config["data_cache_dir"], exist_ok=True)
            os.makedirs(self.config["results_dir"], exist_ok=True)

            extra = {"callbacks": self.callbacks} if self.callbacks else {}
            self.deep_thinking_llm = create_tier_client(self.config, "deep", **extra).get_llm()
            self.quick_thinking_llm = create_tier_client(self.config, "quick", **extra).get_llm()

            self.memory_log = TradingMemoryLog(self.config)

            self.conditional_logic = ConditionalLogic(
                max_debate_rounds=self.config["max_debate_rounds"],
                max_risk_discuss_rounds=self.config["max_risk_discuss_rounds"],
            )
            # An analyst takes two graph steps per tool round, plus its first turn
            # and its wrap-up; a limit past the recursion limit would end the run
            # there instead.
            max_tool_rounds, max_recur_limit = self.config["max_tool_rounds"], self.config["max_recur_limit"]
            if ANALYSTS_PER_TOOL_ROUND * max_tool_rounds + 2 >= max_recur_limit:
                raise ValueError(
                    f"max_tool_rounds={max_tool_rounds} needs max_recur_limit above {ANALYSTS_PER_TOOL_ROUND * max_tool_rounds + 2}"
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

            # Graph-shape-affecting run choices, kept for the checkpoint signature.
            self.selected_analysts = tuple(selected_analysts)

            # Set up the graph: keep the workflow for recompilation with a checkpointer.
            self.workflow = self.graph_setup.setup_graph(selected_analysts, memory_node=self._memory_step)
            self.graph = self.workflow.compile()
            self._checkpointer_ctx = None
            self._resuming = False
