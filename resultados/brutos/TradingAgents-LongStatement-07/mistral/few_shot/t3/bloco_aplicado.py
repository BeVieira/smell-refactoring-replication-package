    def bull_node(state):
        investment_debate_state = state.get("investment_debate_state", {})
        history = investment_debate_state.get("history", "")
        bull_history = investment_debate_state.get("bull_history", "")

        current_response = opponent_argument_or_opening(
            investment_debate_state.get("current_response", ""), "bear analyst"
        )

        reports = {
            "market_report": report_or_absent(state.get("market_report", "")),
            "sentiment_report": report_or_absent(state.get("sentiment_report", "")),
            "news_report": report_or_absent(state.get("news_report", "")),
            "fundamentals_report": report_or_absent(state.get("fundamentals_report", "")),
        }

        instrument_context = get_instrument_context_from_state(state)
        asset_type = state.get("asset_type", "stock")
        target_label = "stock" if asset_type == "stock" else "asset"
        fundamentals_label = (
            "Company fundamentals report"
            if asset_type == "stock"
            else "Asset fundamentals report (may be unavailable for crypto)"
        )

        prompt_parts = [
            f"You are a Bull Analyst advocating for investing in the {target_label}. Your task is to build a strong, evidence-based case emphasizing growth potential, competitive advantages, and positive market indicators. Leverage the provided research and data to address concerns and counter bearish arguments effectively.",
            f"Key points to focus on:",
            "- Growth Potential:",
            "- Competitive Advantages:",
            "- Positive Indicators:",
            "- Bear Counterpoints:",
            "- Engagement:",
            f"Resources available:",
            f"{instrument_context}",
            f"Market research report: {reports['market_report']}",
            f"Social media sentiment report: {reports['sentiment_report']}",
            f"Latest world affairs news: {reports['news_report']}",
            f"{fundamentals_label}: {reports['fundamentals_report']}",
            f"Conversation history of the debate: {history}",
            f"Last bear argument: {current_response}",
        ]

        prompt = "\n".join(prompt_parts) + get_language_instruction()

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

    def report_or_absent(report, default=""):
        return report if report else default
