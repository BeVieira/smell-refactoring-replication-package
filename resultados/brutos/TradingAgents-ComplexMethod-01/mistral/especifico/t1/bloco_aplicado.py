def display_complete_report(final_state):
    console.print(Rule("Complete Analysis Report", style="bold green"))

    analysts, research, trading, risk_reports, portfolio_manager = [], [], [], [], []

    if final_state.get("market_report"):
        analysts.append(("Market Analyst", final_state["market_report"]))
    if final_state.get("sentiment_report"):
        analysts.append(("Sentiment Analyst", final_state["sentiment_report"]))
    if final_state.get("news_report"):
        analysts.append(("News Analyst", final_state["news_report"]))
    if final_state.get("fundamentals_report"):
        analysts.append(("Fundamentals Analyst", final_state["fundamentals_report"]))

    if final_state.get("investment_debate_state"):
        debate = final_state["investment_debate_state"]
        if debate.get("bull_history"):
            research.append(("Bull Researcher", debate["bull_history"]))
        if debate.get("bear_history"):
            research.append(("Bear Researcher", debate["bear_history"]))
        if final_state.get("investment_plan"):
            research.append(("Research Manager", final_state["investment_plan"]))

    if final_state.get("trader_investment_plan"):
        trading.append(("Trader", final_state["trader_investment_plan"]))

    if final_state.get("risk_debate_state"):
        risk = final_state["risk_debate_state"]
        if risk.get("aggressive_history"):
            risk_reports.append(("Aggressive Analyst", risk["aggressive_history"]))
        if risk.get("conservative_history"):
            risk_reports.append(("Conservative Analyst", risk["conservative_history"]))
        if risk.get("neutral_history"):
            risk_reports.append(("Neutral Analyst", risk["neutral_history"]))

    if final_state.get("final_trade_decision"):
        portfolio_manager.append(("Portfolio Manager", final_state["final_trade_decision"]))

    display_sections(console, analysts, "Analyst Team Reports", "[bold]I.[/bold]", "cyan")
    display_sections(console, research, "Research Team Decision", "[bold]II.[/bold]", "magenta")
    display_sections(console, trading, "Trading Team Plan", "[bold]III.[/bold]", "yellow")
    display_sections(console, risk_reports, "Risk Management Team Decision", "[bold]IV.[/bold]", "red")
    display_sections(console, portfolio_manager, "Portfolio Manager Decision", "[bold]V.[/bold]", "green")

def display_sections(console, data, title, border_style, padding):
    if data:
        console.print(Panel(f"{title}", style="bold", border_style=border_style))
        for title, content in data:
            console.print(Panel(Markdown(content), title=title, border_style="blue", padding=padding))
