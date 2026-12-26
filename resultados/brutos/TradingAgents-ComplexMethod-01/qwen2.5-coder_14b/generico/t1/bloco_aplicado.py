def display_complete_report(final_state):
    """Display the complete analysis report sequentially (avoids truncation)."""
    console.print()
    console.print(Rule("Complete Analysis Report", style="bold green"))

    def print_team_reports(team_name, team_data, border_style):
        if team_data:
            console.print(Panel(f"[bold]{team_name}[/bold]", border_style=border_style))
            for title, content in team_data:
                console.print(Panel(Markdown(content), title=title, border_style="blue", padding=(1, 2)))

    # I. Analyst Team Reports
    analysts = [
        ("Market Analyst", final_state.get("market_report")),
        ("Sentiment Analyst", final_state.get("sentiment_report")),
        ("News Analyst", final_state.get("news_report")),
        ("Fundamentals Analyst", final_state.get("fundamentals_report")),
    ]
    analysts = [(title, content) for title, content in analysts if content]
    print_team_reports("I. Analyst Team Reports", analysts, "cyan")

    # II. Research Team Reports
    debate = final_state.get("investment_debate_state", {})
    research = [
        ("Bull Researcher", debate.get("bull_history")),
        ("Bear Researcher", debate.get("bear_history")),
        ("Research Manager", final_state.get("investment_plan")),
    ]
    research = [(title, content) for title, content in research if content]
    print_team_reports("II. Research Team Decision", research, "magenta")

    # III. Trading Team
    if final_state.get("trader_investment_plan"):
        console.print(Panel("[bold]III. Trading Team Plan[/bold]", border_style="yellow"))
        console.print(Panel(Markdown(final_state["trader_investment_plan"]), title="Trader", border_style="blue", padding=(1, 2)))

    # IV. Risk Management Team
    risk = final_state.get("risk_debate_state", {})
    risk_reports = [
        ("Aggressive Analyst", risk.get("aggressive_history")),
        ("Conservative Analyst", risk.get("conservative_history")),
        ("Neutral Analyst", risk.get("neutral_history")),
    ]
    risk_reports = [(title, content) for title, content in risk_reports if content]
    print_team_reports("IV. Risk Management Team Decision", risk_reports, "red")

    # V. Portfolio Manager Decision
    if final_state.get("final_trade_decision"):
        console.print(Panel("[bold]V. Portfolio Manager Decision[/bold]", border_style="green"))
        console.print(Panel(Markdown(final_state["final_trade_decision"]), title="Portfolio Manager", border_style="blue", padding=(1, 2)))
