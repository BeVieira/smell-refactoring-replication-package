def display_complete_report(final_state):
    """Display the complete analysis report sequentially (avoids truncation)."""
    console.print()
    console.print(Rule("Complete Analysis Report", style="bold green"))

    # I. Analyst Team Reports
    analysts = _gather_analyst_reports(final_state)
    if analysts:
        console.print(Panel("[bold]I. Analyst Team Reports[/bold]", border_style="cyan"))
        for title, content in analysts:
            console.print(Panel(Markdown(content), title=title, border_style="blue", padding=(1, 2)))

    # II. Research Team Reports
    research = _gather_research_reports(final_state)
    if research:
        console.print(Panel("[bold]II. Research Team Decision[/bold]", border_style="magenta"))
        for title, content in research:
            console.print(Panel(Markdown(content), title=title, border_style="blue", padding=(1, 2)))

    # III. Trading Team
    if final_state.get("trader_investment_plan"):
        console.print(Panel("[bold]III. Trading Team Plan[/bold]", border_style="yellow"))
        console.print(Panel(Markdown(final_state["trader_investment_plan"]), title="Trader", border_style="blue", padding=(1, 2)))

    # IV. Risk Management Team
    risk_reports = _gather_risk_reports(final_state)
    if risk_reports:
        console.print(Panel("[bold]IV. Risk Management Team Decision[/bold]", border_style="red"))
        for title, content in risk_reports:
            console.print(Panel(Markdown(content), title=title, border_style="blue", padding=(1, 2)))

    # V. Portfolio Manager Decision
    if final_state.get("final_trade_decision"):
        console.print(Panel("[bold]V. Portfolio Manager Decision[/bold]", border_style="green"))
        console.print(Panel(Markdown(final_state["final_trade_decision"]), title="Portfolio Manager", border_style="blue", padding=(1, 2)))


def _gather_analyst_reports(final_state):
    analysts = []
    if final_state.get("market_report"):
        analysts.append(("Market Analyst", final_state["market_report"]))
    if final_state.get("sentiment_report"):
        analysts.append(("Sentiment Analyst", final_state["sentiment_report"]))
    if final_state.get("news_report"):
        analysts.append(("News Analyst", final_state["news_report"]))
    if final_state.get("fundamentals_report"):
        analysts.append(("Fundamentals Analyst", final_state["fundamentals_report"]))
    return analysts


def _gather_research_reports(final_state):
    research = []
    if final_state.get("investment_debate_state"):
        debate = final_state["investment_debate_state"]
        if debate.get("bull_history"):
            research.append(("Bull Researcher", debate["bull_history"]))
        if debate.get("bear_history"):
            research.append(("Bear Researcher", debate["bear_history"]))
    if final_state.get("investment_plan"):
        research.append(("Research Manager", final_state["investment_plan"]))
    return research


def _gather_risk_reports(final_state):
    risk_reports = []
    if final_state.get("risk_debate_state"):
        risk = final_state["risk_debate_state"]
        if risk.get("aggressive_history"):
            risk_reports.append(("Aggressive Analyst", risk["aggressive_history"]))
        if risk.get("conservative_history"):
            risk_reports.append(("Conservative Analyst", risk["conservative_history"]))
        if risk.get("neutral_history"):
            risk_reports.append(("Neutral Analyst", risk["neutral_history"]))
    return risk_reports
