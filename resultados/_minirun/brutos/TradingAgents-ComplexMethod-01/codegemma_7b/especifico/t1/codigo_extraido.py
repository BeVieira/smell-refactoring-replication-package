def display_complete_report(final_state):
    """Display the complete analysis report sequentially (avoids truncation)."""
    console.print()
    console.print(Rule("Complete Analysis Report", style="bold green"))

    display_analyst_reports(final_state)
    display_research_reports(final_state)
    display_trading_reports(final_state)
    display_risk_reports(final_state)
    display_portfolio_reports(final_state)

def display_analyst_reports(final_state):
    analysts = [
        ("Market Analyst", final_state.get("market_report")),
        ("Sentiment Analyst", final_state.get("sentiment_report")),
        ("News Analyst", final_state.get("news_report")),
        ("Fundamentals Analyst", final_state.get("fundamentals_report")),
    ]
    if analysts:
        console.print(Panel("[bold]I. Analyst Team Reports[/bold]", border_style="cyan"))
        for title, content in analysts:
            console.print(Panel(Markdown(content), title=title, border_style="blue", padding=(1, 2)))

def display_research_reports(final_state):
    debate = final_state.get("investment_debate_state")
    if debate:
        research = [
            ("Bull Researcher", debate.get("bull_history")),
            ("Bear Researcher", debate.get("bear_history")),
            ("Research Manager", final_state.get("investment_plan")),
        ]
        if research:
            console.print(Panel("[bold]II. Research Team Decision[/bold]", border_style="magenta"))
            for title, content in research:
                console.print(Panel(Markdown(content), title=title, border_style="blue", padding=(1, 2)))

def display_trading_reports(final_state):
    if final_state.get("trader_investment_plan"):
        console.print(Panel("[bold]III. Trading Team Plan[/bold]", border_style="yellow"))
        console.print(Panel(Markdown(final_state["trader_investment_plan"]), title="Trader", border_style="blue", padding=(1, 2)))

def display_risk_reports(final_state):
    risk = final_state.get("risk_debate_state")
    if risk:
        risk_reports = [
            ("Aggressive Analyst", risk.get("aggressive_history")),
            ("Conservative Analyst", risk.get("conservative_history")),
            ("Neutral Analyst", risk.get("neutral_history")),
        ]
        if risk_reports:
            console.print(Panel("[bold]IV. Risk Management Team Decision[/bold]", border_style="red"))
            for title, content in risk_reports:
                console.print(Panel(Markdown(content), title=title, border_style="blue", padding=(1, 2)))

def display_portfolio_reports(final_state):
    if final_state.get("final_trade_decision"):
        console.print(Panel("[bold]V. Portfolio Manager Decision[/bold]", border_style="green"))
        console.print(Panel(Markdown(final_state["final_trade_decision"]), title="Portfolio Manager", border_style="blue", padding=(1, 2)))
