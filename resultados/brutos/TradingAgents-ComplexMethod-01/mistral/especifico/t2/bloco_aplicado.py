def display_complete_report(final_state):
    analysts, research, trading, risk_reports, portfolio_manager = [], [], [], [], []

    analysts_reports = [
        ("Market Analyst", final_state.get("market_report")) if final_state.get("market_report") else None,
        ("Sentiment Analyst", final_state.get("sentiment_report")) if final_state.get("sentiment_report") else None,
        ("News Analyst", final_state.get("news_report")) if final_state.get("news_report") else None,
        ("Fundamentals Analyst", final_state.get("fundamentals_report")) if final_state.get("fundamentals_report") else None
    ]

    debate = final_state.get("investment_debate_state")
    research = [
        ("Research Manager", final_state.get("investment_plan")) if final_state.get("investment_plan") else None
    ]
    if debate:
        research.extend([
            ("Bull Researcher", debate.get("bull_history")) if debate.get("bull_history") else None,
            ("Bear Researcher", debate.get("bear_history")) if debate.get("bear_history") else None
        ])

    trading.append(("Trader", final_state.get("trader_investment_plan")))

    risk_reports_reports = [
        ("Aggressive Analyst", risk.get("aggressive_history")) if risk.get("aggressive_history") else None,
        ("Conservative Analyst", risk.get("conservative_history")) if risk.get("conservative_history") else None,
        ("Neutral Analyst", risk.get("neutral_history")) if risk.get("neutral_history") else None
    ]

    final_trade_decision = final_state.get("final_trade_decision")
    portfolio_manager.append(("Portfolio Manager", final_trade_decision))

    display_sections(console, analysts_reports, "Analyst Team Reports", "[bold]I.[/bold]", "cyan")
    display_sections(console, research, "Research Team Decision", "[bold]II.[/bold]", "magenta")
    display_sections(console, trading, "Trading Team Plan", "[bold]III.[/bold]", "yellow")
    display_sections(console, risk_reports_reports, "Risk Management Team Decision", "[bold]IV.[/bold]", "red")
    display_sections(console, portfolio_manager, "Portfolio Manager Decision", "[bold]V.[/bold]", "green")

def display_sections(console, data, title, border_style, padding):
    if data:
        console.print(Panel(f"{title}", style="bold", border_style=border_style))
        for title, content in data:
            console.print(Panel(Markdown(content), title=title, border_style="blue", padding=padding))
