def display_complete_report(final_state):
    """Display the complete analysis report sequentially (avoids truncation)."""
    console.print()
    console.print(Rule("Complete Analysis Report", style="bold green"))

    # I. Analyst Team Reports
    display_section("I. Analyst Team Reports", _gather_analyst_reports(final_state), border_style="cyan")

    # II. Research Team Reports
    display_section("II. Research Team Decision", _gather_research_reports(final_state), border_style="magenta")

    # III. Trading Team
    display_single_report("III. Trading Team Plan", final_state.get("trader_investment_plan"), border_style="yellow")

    # IV. Risk Management Team
    display_section("IV. Risk Management Team Decision", _gather_risk_reports(final_state), border_style="red")

    # V. Portfolio Manager Decision
    display_single_report("V. Portfolio Manager Decision", final_state.get("final_trade_decision"), border_style="green")


def display_section(title, reports, border_style):
    if reports:
        console.print(Panel(f"[bold]{title}[/bold]", border_style=border_style))
        for report_title, content in reports:
            console.print(Panel(Markdown(content), title=report_title, border_style="blue", padding=(1, 2)))


def display_single_report(title, content, border_style):
    if content:
        console.print(Panel(f"[bold]{title}[/bold]", border_style=border_style))
        console.print(Panel(Markdown(content), title="Trader", border_style="blue", padding=(1, 2)))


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
