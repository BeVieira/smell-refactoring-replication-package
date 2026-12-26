def display_complete_report(final_state):
    console.print(Rule("Complete Analysis Report", style="bold green"))

    analyst_reports = _get_analyst_reports(final_state)
    if analyst_reports:
        console.print(Panel("[bold]I. Analyst Team Reports[/bold]", border_style="cyan"))
        for title, content in analyst_reports:
            console.print(Panel(Markdown(content), title=title, border_style="blue", padding=(1, 2)))

    research_reports = _get_research_reports(final_state)
    if research_reports:
        console.print(Panel("[bold]II. Research Team Decision[/bold]", border_style="magenta"))
        for title, content in research_reports:
            console.print(Panel(Markdown(content), title=title, border_style="blue", padding=(1, 2)))

    trader_plan = _get_trader_plan(final_state)
    if trader_plan:
        console.print(Panel("[bold]III. Trading Team Plan[/bold]", border_style="yellow"))
        console.print(Panel(Markdown(trader_plan), title="Trader", border_style="blue", padding=(1, 2)))

    risk_reports = _get_risk_reports(final_state)
    if risk_reports:
        console.print(Panel("[bold]IV. Risk Management Team Decision[/bold]", border_style="red"))
        for title, content in risk_reports:
            console.print(Panel(Markdown(content), title=title, border_style="blue", padding=(1, 2)))

    final_decision = _get_final_decision(final_state)
    if final_decision:
        console.print(Panel("[bold]V. Portfolio Manager Decision[/bold]", border_style="green"))
        console.print(Panel(Markdown(final_decision), title="Portfolio Manager", border_style="blue", padding=(1, 2)))

def _get_analyst_reports(final_state):
    reports = []
    for report_type in ["market", "sentiment", "news", "fundamentals"]:
        if final_state.get(report_type):
            reports.append((report_type.capitalize(), final_state[report_type]))
    return reports

def _get_research_reports(final_state):
    debate = final_state.get("investment_debate_state")
    research = []
    if debate and debate.get("bull_history"):
        research.append(("Bull Researcher", debate["bull_history"]))
    if debate and debate.get("bear_history"):
        research.append(("Bear Researcher", debate["bear_history"]))
    if final_state.get("investment_plan"):
        research.append(("Research Manager", final_state["investment_plan"]))
    return research

def _get_trader_plan(final_state):
    return final_state.get("trader_investment_plan")

def _get_risk_reports(final_state):
    risk = final_state["risk_debate_state"]
    risk_reports = []
    if risk and risk.get("aggressive_history"):
        risk_reports.append(("Aggressive Analyst", risk["aggressive_history"]))
    if risk and risk.get("conservative_history"):
        risk_reports.append(("Conservative Analyst", risk["conservative_history"]))
    if risk and risk.get("neutral_history"):
        risk_reports.append(("Neutral Analyst", risk["neutral_history"]))
    return risk_reports

def _get_final_decision(final_state):
    return final_state.get("final_trade_decision")
