from rich import console, markdown, panel, rule

def display_complete_report(final_state):
    console = console.Console()

    console.print(rule.Rule("Complete Analysis Report", style="bold green"))

    display_reports(final_state)

def display_reports(final_state):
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
        console.print(panel.Panel("[bold]I. Analyst Team Reports[/bold]", border_style="cyan"))
        for title, content in analysts:
            console.print(panel.Panel(markdown.Markdown(content), title=title, border_style="blue", padding=(1, 2)))

def display_research_reports(final_state):
    debate = final_state.get("investment_debate_state")

    if debate:
        research = [
            ("Bull Researcher", debate.get("bull_history")),
            ("Bear Researcher", debate.get("bear_history")),
            ("Research Manager", final_state.get("investment_plan")),
        ]

        console.print(panel.Panel("[bold]II. Research Team Decision[/bold]", border_style="magenta"))
        for title, content in research:
            console.print(panel.Panel(markdown.Markdown(content), title=title, border_style="blue", padding=(1, 2)))

def display_trading_reports(final_state):
    if final_state.get("trader_investment_plan"):
        console.print(panel.Panel("[bold]III. Trading Team Plan[/bold]", border_style="yellow"))
        console.print(panel.Panel(markdown.Markdown(final_state["trader_investment_plan"]), title="Trader", border_style="blue", padding=(1, 2)))

def display_risk_reports(final_state):
    risk = final_state.get("risk_debate_state")

    if risk:
        risk_reports = [
            ("Aggressive Analyst", risk.get("aggressive_history")),
            ("Conservative Analyst", risk.get("conservative_history")),
            ("Neutral Analyst", risk.get("neutral_history")),
        ]

        console.print(panel.Panel("[bold]IV. Risk Management Team Decision[/bold]", border_style="red"))
        for title, content in risk_reports:
            console.print(panel.Panel(markdown.Markdown(content), title=title, border_style="blue", padding=(1, 2)))

def display_portfolio_reports(final_state):
    if final_state.get("final_trade_decision"):
        console.print(panel.Panel("[bold]V. Portfolio Manager Decision[/bold]", border_style="green"))
        console.print(panel.Panel(markdown.Markdown(final_state["final_trade_decision"]), title="Portfolio Manager", border_style="blue", padding=(1, 2)))
