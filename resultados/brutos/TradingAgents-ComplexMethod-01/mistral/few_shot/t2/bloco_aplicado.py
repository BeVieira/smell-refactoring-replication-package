def display_complete_report(final_state):
    console.print(Rule("Complete Analysis Report", style="bold green"))

    reports = [
        (_get_reports("analyst", final_state), "[bold]I. Analyst Team Reports[/bold]"),
        (_get_reports("research", final_state), "[bold]II. Research Team Decision[/bold]"),
        (_get_reports("trader", final_state), "[bold]III. Trading Team Plan[/bold]"),
        (_get_risk_reports(final_state), "[bold]IV. Risk Management Team Decision[/bold]"),
        (_get_final_decision(final_state), "[bold]V. Portfolio Manager Decision[/bold]")
    ]

    for title, content in reports:
        console.print(Panel(Markdown(content), title=title, border_style="blue", padding=(1, 2)))

def _get_reports(team, final_state):
    report_types = {
        "analyst": ["market", "sentiment", "news", "fundamentals"],
        "research": ["investment_debate_state", "investment_plan"],
        "trader": "trader_investment_plan",
        "risk": "risk_debate_state"
    }

    reports = []
    for report_type in report_types[team]:
        if final_state.get(report_type):
            reports.append((team.capitalize(), final_state[report_type]))
    return reports
