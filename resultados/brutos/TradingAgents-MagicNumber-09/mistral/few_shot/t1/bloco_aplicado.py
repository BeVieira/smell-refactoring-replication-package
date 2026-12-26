    DEFAULT_CONFIG = {
        "data_cache_dir": "data_cache",
        "results_dir": "results",
        "max_debate_rounds": 10,
        "max_risk_discuss_rounds": 5,
        "max_tool_rounds": 10,
        "max_recur_limit": 2 * 10 + 2 + 1,  # Adding 1 for the initial setup
    }

    MAX_RECUR_LIMIT_OFFSET = 2 * DEFAULT_CONFIG["max_tool_rounds"] + 2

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

        max_recur_limit = self.config["max_recur_limit"]
        if max_recur_limit < MAX_RECUR_LIMIT_OFFSET:
            raise ValueError(
                f"max_recur_limit={max_recur_limit} needs to be above {MAX_RECUR_LIMIT_OFFSET}"
            )

        self.graph_setup = GraphSetup(
            self.quick_thinking_llm,
            self.deep_thinking_llm,
            self.conditional_logic,
            self.config["max_tool_rounds"],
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
