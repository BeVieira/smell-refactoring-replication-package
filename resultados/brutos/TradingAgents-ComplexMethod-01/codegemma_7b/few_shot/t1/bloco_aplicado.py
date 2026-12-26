def display_complete_report(final_state):
    """Display the complete analysis report sequentially (avoids truncation)."""
    console.print()
    console.print(Rule("Complete Analysis Report", style="bold green"))

    # I. Analyst Team Reports
    display_reports(final_state, "market_report", "sentiment_report", "news_report", "fundamentals_report")

    # II. Research Team Reports
    display_reports(final_state, "bull_history", "bear_history", "investment_plan")

    # III. Trading Team
    display_report(final_state, "trader_investment_plan")

    # IV. Risk Management Team
    display_reports(final_state, "aggressive_history", "conservative_history", "neutral_history")

    # V. Portfolio Manager Decision
    display_report(final_state, "final_trade_decision")

def display_reports(final_state, *report_keys):
    reports = [(title, content) for title, content in [
        (title, final_state[key])
        for title, key in zip(
            ["Market Analyst", "Sentiment Analyst", "News Analyst", "Fundamentals Analyst"], report_keys
        )
        if key in final_state
    ]]
    if reports:
        console.print(Panel("[bold]I. Analyst Team Reports[/bold]", border_style="cyan"))
        for title, content in reports:
            console.print(Panel(Markdown(content), title=title, border_style="blue", padding=(1, 2)))

def display_report(final_state, report_key):
    if report_key in final_state:
        console.print(Panel("[bold]III. Trading Team Plan[/bold]", border_style="yellow"))
        console.print(Panel(Markdown(final_state[report_key]), title="Trader", border_style="blue", padding=(1, 2)))
