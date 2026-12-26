def update_display(layout, spinner_text=None, stats_handler=None, start_time=None):
    header_panel = create_header_panel()
    layout["header"].update(header_panel)

    progress_table = create_progress_table()
    layout["progress"].update(Panel(progress_table))

    messages_table = create_messages_table()
    layout["messages"].update(Panel(messages_table))

    analysis_panel = create_analysis_panel()
    layout["analysis"].update(analysis_panel)

    footer_panel = create_footer_panel(stats_handler, start_time)
    layout["footer"].update(Panel(footer_panel))

def create_header_panel():
    header = Panel(
        "[bold green]Welcome to TradingAgents CLI[/bold green]\n"
        "[dim]© [Tauric Research](https://github.com/TauricResearch)[/dim]",
        title="Welcome to TradingAgents",
        border_style="green",
        padding=(1, 2),
        expand=True,
    )
    return header

def create_progress_table():
    progress_table = Table(
        show_header=True,
        header_style="bold magenta",
        show_footer=False,
        box=box.SIMPLE_HEAD,
        padding=(0, 2),
        expand=True,
    )
    progress_table.add_column("Team", style="cyan", justify="center", width=20)
    progress_table.add_column("Agent", style="green", justify="center", width=20)
    progress_table.add_column("Status", style="yellow", justify="center", width=20)
    return progress_table

def create_messages_table():
    messages_table = Table(
        show_header=True,
        header_style="bold magenta",
        show_footer=False,
        expand=True,
        box=box.MINIMAL,
        show_lines=True,
        padding=(0, 1),
    )
    messages_table.add_column("Time", style="cyan", width=8, justify="center")
    messages_table.add_column("Type", style="green", width=10, justify="center")
    messages_table.add_column(
        "Content", style="white", no_wrap=False, ratio=1
    )
    return messages_table

def create_analysis_panel(message_buffer):
    if message_buffer.current_report:
        return Panel(
            Markdown(message_buffer.current_report),
            title="Current Report",
            border_style="green",
            padding=(1, 2),
        )
    return Panel(
        "[italic]Waiting for analysis report...[/italic]",
        title="Current Report",
        border_style="green",
        padding=(1, 2),
    )

def create_footer_panel(stats_handler, start_time):
    stats_parts = create_stats_parts(stats_handler)
    elapsed_time = create_elapsed_time(start_time)
    stats_table = create_stats_table(stats_parts)
    return Panel(stats_table, border_style="grey50")

def create_stats_parts(stats_handler):
    agents_completed, agents_total = get_agent_stats()
    reports_completed, reports_total = get_report_stats()

    stats_parts = [f"Agents: {agents_completed}/{agents_total}"]

    if stats_handler:
        stats = stats_handler.get_stats()
        stats_parts.append(f"LLM: {stats['llm_calls']}")
        stats_parts.append(f"Tools: {stats['tool_calls']}")

        tokens_str = create_tokens_str(stats)
        stats_parts.append(tokens_str)

    stats_parts.append(f"Reports: {reports_completed}/{reports_total}")
    return stats_parts

def create_elapsed_time(start_time):
    if start_time:
        elapsed = time.time() - start_time
        elapsed_str = f"\u23f1 {int(elapsed // 60):02d}:{int(elapsed % 60):02d}"
        return elapsed_str
    return ""

def create_stats_table(stats_parts):
    stats_table = Table(show_header=False, box=None, padding=(0, 2), expand=True)
    stats_table.add_column("Stats", justify="center")
    stats_table.add_row(" | ".join(stats_parts))
    return stats_table

def get_agent_stats():
    agents_completed = sum(
        1 for status in message_buffer.agent_status.values() if status == "completed"
    )
    agents_total = len(message_buffer.agent_status)
    return agents_completed, agents_total

def get_report_stats():
    reports_completed = message_buffer.get_completed_reports_count()
    reports_total = len(message_buffer.report_sections)
    return reports_completed, reports_total

def create_tokens_str(stats):
    if stats["tokens_in"] > 0 or stats["tokens_out"] > 0:
        tokens_str = f"Tokens: {format_tokens(stats['tokens_in'])}\u2191 {format_tokens(stats['tokens_out'])}\u2193"
    else:
        tokens_str = "Tokens: --"
    return tokens_str

def format_tokens(tokens):
    return f"[bold magenta]{tokens:,}[/bold magenta]"
