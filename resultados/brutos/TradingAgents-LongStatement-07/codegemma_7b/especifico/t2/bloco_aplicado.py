    def bull_node(state) -> dict:
        investment_debate_state = state["investment_debate_state"]
        history = investment_debate_state.get("history", "")
        bull_history = investment_debate_state.get("bull_history", "")

        current_response = opponent_argument_or_opening(
            investment_debate_state.get("current_response", ""), "bear analyst"
        )
        market_research_report = report_or_absent(state["market_report"], "market")
        sentiment_report = report_or_absent(state["sentiment_report"], "sentiment")
        news_report = report_or_absent(state["news_report"], "news")
        fundamentals_report = report_or_absent(state["fundamentals_report"], "fundamentals")
        instrument_context = get_instrument_context_from_state(state)
        asset_type = state.get("asset_type", "stock")
        target_label = "stock" if asset_type == "stock" else "asset"
        fundamentals_label = (
            "Company fundamentals report"
            if asset_type == "stock"
            else "Asset fundamentals report (may be unavailable for crypto)"
        )

        prompt = generate_prompt(instrument_context, market_research_report, sentiment_report, news_report, fundamentals_report, history, current_response)

        response = llm.invoke(prompt)

        arguments = [
            f"Bull Analyst: {response.content}",
            f"Bear Analyst: {current_response}"
        ]

        new_investment_debate_state = {
            "history": history + "\n".join(arguments),
            "bull_history": bull_history + "\n".join(arguments),
            "bear_history": investment_debate_state.get("bear_history", ""),
            "current_response": arguments[-1],
            "count": investment_debate_state["count"] + 1,
        }

        return {"investment_debate_state": new_investment_debate_state}
