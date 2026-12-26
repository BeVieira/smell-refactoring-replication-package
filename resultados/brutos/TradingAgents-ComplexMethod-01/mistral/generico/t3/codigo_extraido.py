from typing import Dict
from rich import console, panel, rule, markdown
from rich.panel import Panel as RichPanel
from rich.table import Table

class Report:
    def __init__(self, title: str, content: str):
        self.title = title
        self.content = content

class AnalystReport(Report):
    def __init__(self, title: str, report: Report):
        super().__init__(title, f"{markdown(report.content)}")

class ResearchReport(Report):
    def __init__(self, title: str, report: Report):
        super().__init__(title, f"{markdown(report.content)}")

class Debate:
    def __init__(self, bull_history, bear_history, investment_plan):
        self.bull_history = bull_history if bull_history else Report("", "")
        self.bear_history = bear_history if bear_history else Report("", "")
        self.investment_plan = investment_plan if investment_plan else Report("", "")

class TradingPlan(Report):
    pass

class RiskDebate:
    def __init__(self, aggressive_history, conservative_history, neutral_history):
        self.aggressive_history = aggressive_history if aggressive_history else Report("", "")
        self.conservative_history = conservative_history if conservative_history else Report("", "")
        self.neutral_history = neutral_history if neutral_history else Report("", "")

class FinalTradeDecision(Report):
    pass

def display_complete_report(final_state: Dict):
    console.clear()
    console.print(Rule("Complete Analysis Report", style="bold green"))

    analysts = []
    if final_state.get("market_report"):
        analysts.append(AnalystReport("Market Analyst", final_state["market_report"]))
    if final_state.get("sentiment_report"):
        analysts.append(AnalystReport("Sentiment Analyst", final_state["sentiment_report"]))
    if final_state.get("news_report"):
        analysts.append(AnalystReport("News Analyst", final_state["news_report"]))
    if final_state.get("fundamentals_report"):
        analysts.append(AnalystReport("Fundamentals Analyst", final_state["fundamentals_report"]))
    if analysts:
        table = Table(show_header=True, header_style="cyan")
        table.add_column("Title", style="bold", justify="center")
        table.add_column("Content", style="dim", justify="center")
        for report in analysts:
            table.add_row(report.title, report.content)
        console.print(table)

    debate = Debate(final_state.get("investment_debate_state").get("bull_history", Report("", "")),
                     final_state.get("investment_debate_state").get("bear_history", Report("", "")),
                     final_state.get("investment_debate_state").get("investment_plan", Report("", "")))
    research = [
        ResearchReport("Bull Researcher", debate.bull_history),
        ResearchReport("Bear Researcher", debate.bear_history),
        ResearchReport("Research Manager", debate.investment_plan),
    ]
    if research:
        table = Table(show_header=True, header_style="magenta")
        table.add_column("Title", style="bold", justify="center")
        table.add_column("Content", style="dim", justify="center")
        for report in research:
            table.add_row(report.title, report.content)
        console.print(table)

    if final_state.get("trader_investment_plan"):
        console.print(RichPanel(Markdown(final_state["trader_investment_plan"]), title="Trader", border_style="blue", padding=(1, 2)))

    risk = RiskDebate(final_state.get("risk_debate_state").get("aggressive_history", Report("", "")),
                       final_state.get("risk_debate_state").get("conservative_history", Report("", "")),
                       final_state.get("risk_debate_state").get("neutral_history", Report("", "")))
    risk_reports = [
        AnalystReport(f"Aggressive Analyst ({risk.aggressive_history.title})", risk.aggressive_history),
        AnalystReport(f"Conservative Analyst ({risk.conservative_history.title})", risk.conservative_history),
        AnalystReport(f"Neutral Analyst ({risk.neutral_history.title})", risk.neutral_history),
    ]
    if risk_reports:
        table = Table(show_header=True, header_style="red")
        table.add_column("Title", style="bold", justify="center")
        table.add_column("Content", style="dim", justify="center")
        for report in risk_reports:
            table.add_row(report.title, report.content)
        console.print(table)

    if final_state.get("final_trade_decision"):
        console.print(RichPanel(Markdown(final_state["final_trade_decision"]), title="Portfolio Manager", border_style="blue", padding=(1, 2)))
