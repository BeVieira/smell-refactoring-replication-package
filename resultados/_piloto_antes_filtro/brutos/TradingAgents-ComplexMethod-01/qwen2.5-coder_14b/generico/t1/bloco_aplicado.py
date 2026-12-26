from rich.panel import Panel
from rich.table import Table
from rich.spinner import Spinner
from rich.text import Text
from rich.markdown import Markdown
import time

def update_display(layout, spinner_text=None, stats_handler=None, start_time=None):
    def create_welcome_panel():
        return Panel(
            "[bold green]Welcome to TradingAgents CLI[/bold green]\n"
            "[dim]© [Tauric Research](https://github.com/TauricResearch)[/dim]",
            title="Welcome to TradingAgents",
            border_style="green",
            padding=(1, 2),
            expand=True,
        )

    def create_progress_table():
        table = Table(
            show_header=True,
            header_style="bold magenta",
            show_footer=False,
            box=box.SIMPLE_HEAD,
            title=None,
            padding=(0, 2),
            expand=True,
        )
        table.add_column("Team", style="cyan", justify="center", width=20)
        table.add_column("Agent", style="green", justify="center", width=20)
        table.add_column("Status", style="yellow", justify="center", width=20)
        return table

    def add_agent_rows(table, teams):
        for team, agents in teams.items():
            first_agent = agents[0]
            status = message_buffer.agent_status.get(first_agent, "pending")
            status_cell = create_status_cell(status)
            table.add_row(team, first_agent, status_cell)

            for agent in agents[1:]:
                status = message_buffer.agent_status.get(agent, "pending")
                status_cell = create_status_cell(status)
                table.add_row("", agent, status_cell)

            table.add_row("─" * 20, "─" * 20, "─" * 20, style="dim")

    def create_status_cell(status):
        if status == "in_progress":
            return Spinner("dots", text="[blue]in_progress[/blue]", style="bold cyan")
        else:
            status_color = {
                "pending": "yellow",
                "completed": "green",
                "error": "red",
            }.get(status, "white")
            return f"[{status_color}]{status}[/{status_color}]"

    def create_messages_table():
        table = Table(
            show_header=True,
            header_style="bold magenta",
            show_footer=False,
            expand=True,
            box=box.MINIMAL,
            show_lines=True,
            padding=(0, 1),
        )
        table.add_column("Time", style="cyan", width=8, justify="center")
        table.add_column("Type", style="green", width=10, justify="center")
        table.add_column("Content", style="white", no_wrap=False, ratio=1)
        return table

    def add_messages_rows(table, recent_messages):
        for timestamp, msg_type, content in recent_messages:
            wrapped_content = Text(content, overflow="fold")
            table.add_row(timestamp, msg_type, wrapped_content)

    def create_analysis_panel():
        if message_buffer.current_report:
            return Panel(
                Markdown(message_buffer.current_report),
                title="Current Report",
                border_style="green",
                padding=(1, 2),
            )
        else:
            return Panel(
                "[italic]Waiting for analysis report...[/italic]",
                title="Current Report",
                border_style="green",
                padding=(1, 2),
            )

    def create_stats_table():
        table = Table(show_header=False, box=None, padding=(0, 2), expand=True)
        table.add_column("Stats", justify="center")
        return table

    def add_stats_rows(table, stats_parts):
        table.add_row(" | ".join(stats_parts))

    # Header with welcome message
    layout["header"].update(create_welcome_panel())

    # Progress panel showing agent status
    progress_table = create_progress_table()
    all_teams = {
        "Analyst Team": [
            "Market Analyst",
            "Sentiment Analyst",
            "News Analyst",
            "Fundamentals Analyst",
        ],
        "Research Team": ["Bull Researcher", "Bear Researcher", "Research Manager"],
        "Trading Team": ["Trader"],
        "Risk Management": ["Aggressive Analyst", "Neutral Analyst", "Conservative Analyst"],
        "Portfolio Management": ["Portfolio Manager"],
    }

    teams = {team: [a for a in agents if a in message_buffer.agent_status] for team, agents in all_teams.items() if any(a in message_buffer.agent_status for a in agents)}
    add_agent_rows(progress_table, teams)
    layout["progress"].update(Panel(progress_table, title="Progress", border_style="cyan", padding=(1, 2)))

    # Messages panel showing recent messages and tool calls
    messages_table = create_messages_table()
    all_messages = [
        (timestamp, "Tool", f"{tool_name}: {format_tool_args(args)}")
        for timestamp, tool_name, args in message_buffer.tool_calls
    ] + [
        (timestamp, msg_type, str(content)[:197] + "..." if len(str(content)) > 200 else str(content))
        for timestamp, msg_type, content in message_buffer.messages
    ]
    all_messages.sort(key=lambda x: x[0], reverse=True)
    recent_messages = all_messages[:12]
    add_messages_rows(messages_table, recent_messages)
    layout["messages"].update(Panel(messages_table, title="Messages & Tools", border_style="blue", padding=(1, 2)))

    # Analysis panel showing current report
    layout["analysis"].update(create_analysis_panel())

    # Footer with statistics
    agents_completed = sum(1 for status in message_buffer.agent_status.values() if status == "completed")
    agents_total = len(message_buffer.agent_status)
    reports_completed = message_buffer.get_completed_reports_count()
    reports_total = len(message_buffer.report_sections)
    stats_parts = [f"Agents: {agents_completed}/{agents_total}"]

    if stats_handler:
        stats = stats_handler.get_stats()
        stats_parts.append(f"LLM: {stats['llm_calls']}")
        stats_parts.append(f"Tools: {stats['tool_calls']}")
        tokens_str = f"Tokens: {format_tokens(stats['tokens_in'])}\u2191 {format_tokens(stats['tokens_out'])}\u2193" if stats["tokens_in"] > 0 or stats["tokens_out"] > 0 else "Tokens: --"
        stats_parts.append(tokens_str)

    stats_parts.append(f"Reports: {reports_completed}/{reports_total}")

    if start_time:
        elapsed = time.time() - start_time
        elapsed_str = f"\u23f1 {int(elapsed // 60):02d}:{int(elapsed % 60):02d}"
        stats_parts.append(elapsed_str)

    stats_table = create_stats_table()
    add_stats_rows(stats_table, stats_parts)
    layout["footer"].update(Panel(stats_table, border_style="grey50"))
