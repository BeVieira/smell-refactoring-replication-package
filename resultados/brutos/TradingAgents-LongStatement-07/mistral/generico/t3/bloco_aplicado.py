    def get_bull_argument(state):
        investment_debate_state = state["investment_debate_state"]
        history = investment_debate_state.get("history", "")
        bull_history = investment_debate_state.get("bull_history", "")

        current_response = opponent_argument_or_opening(
            investment_debate_state.get("current_response", ""), "bear analyst"
        )

        market_research_report = get_report(state, "market_report", "market")
        sentiment_report = get_report(state, "sentiment_report", "sentiment")
        news_report = get_report(state, "news_report", "news")
        fundamentals_report = get_report(state, "fundamentals_report", "fundamentals")
        asset_type = state.get("asset_type", "stock")
        target_label = "stock" if asset_type == "stock" else "asset"
        fundamentals_label = (
            "Company fundamentals report"
            if asset_type == "stock"
            else "Asset fundamentals report (may be unavailable for crypto)"
        )

        prompt_parts = [
            f"You are a Bull Analyst advocating for investing in the {target_label}. Your task is to build a strong, evidence-based case emphasizing growth potential, competitive advantages, and positive market indicators. Leverage the provided research and data to address concerns and counter bearish arguments effectively.\n",
            f"Key points to focus on:\n- Growth Potential: Highlight the company's market opportunities, revenue projections, and scalability.\n",
            f"- Competitive Advantages: Emphasize factors like unique products, strong branding, or dominant market positioning.\n",
            f"- Positive Indicators: Use financial health, industry trends, and recent positive news as evidence.\n",
            f"- Bear Counterpoints: Critically analyze the bear argument with specific data and sound reasoning, addressing concerns thoroughly and showing why the bull perspective holds stronger merit.\n",
            f"- Engagement: Present your argument in a conversational style, engaging directly with the bear analyst's points and debating effectively rather than just listing data.\n",
            f"\nResources available:\n{get_instrument_context_from_state(state)}\n",
            f"{market_research_report}\n",
            f"{sentiment_report}\n",
            f"{news_report}\n",
            f"{fundamentals_label}: {fundamentals_report}\n",
            f"Conversation history of the debate: {history}\n",
            f"Last bear argument: {current_response}\n",
        ]

        prompt = "".join(prompt_parts) + get_language_instruction()

        response = llm.invoke(prompt)

        argument = f"Bull Analyst: {response.content}"

        new_investment_debate_state = {
            "history": history + "\n" + argument,
            "bull_history": bull_history + "\n" + argument,
            "bear_history": investment_debate_state.get("bear_history", ""),
            "current_response": argument,
            "count": investment_debate_state["count"] + 1,
        }

        return {"investment_debate_state": new_investment_debate_state}

    def get_report(state, report_key, report_type):
        report = state.get(report_key, "")
        if not report:
            return f"No {report_type} report available."
        return report
