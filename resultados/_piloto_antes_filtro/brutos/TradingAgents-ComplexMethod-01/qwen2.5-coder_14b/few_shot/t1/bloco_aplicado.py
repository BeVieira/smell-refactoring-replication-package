def update_display(layout, spinner_text=None, stats_handler=None, start_time=None):
    _update_header(layout)
    _update_progress_panel(layout)
    _update_messages_panel(layout)
    _update_analysis_panel(layout)
    _update_footer(layout, stats_handler, start_time)


def _update_header(layout):
    layout["header"].update(
        Panel(
            "[bold green]Welcome to TradingAgents CLI[/bold green]\n"
            "[dim]© [Tauric Research](https://github.com/TauricResearch)[/dim]",
            title="Welcome to TradingAgents",
            border_style="green",
            padding=(1, 2),
            expand=True,
        )
    )


def _update_progress_panel(layout):
    progress_table = _create_progress_table()
    _populate_progress_table(progress_table)
    layout["progress"].update(
        Panel(progress_table, title="Progress", border_style="cyan", padding=(1, 2))
    )


def _create_progress_table():
    return Table(
        show_header=True,
        header_style="bold magenta",
        show_footer=False,
        box=box.SIMPLE_HEAD,
        title=None,
        padding=(0, 2),
        expand=True,
    )


def _populate_progress_table(progress_table):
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

    for team, agents in teams.items():
        first_agent = agents[0]
        status = message_buffer.agent_status.get(first_agent, "pending")
        status_cell = _create_status_cell(status)
        progress_table.add_row(team, first_agent, status_cell)

        for agent in agents[1:]:
            status = message_buffer.agent_status.get(agent, "pending")
            status_cell = _create_status_cell(status)
            progress_table.add_row("", agent, status_cell)

        progress_table.add_row("─" * 20, "─" * 20, "─" * 20, style="dim")


def _create_status_cell(status):
    if status == "in_progress":
        return Spinner("dots", text="[blue]in_progress[/blue]", style="bold cyan")
    else:
        status_color = {
            "pending": "yellow",
            "completed": "green",
            "error": "red",
        }.get(status, "white")
        return f"[{status_color}]{status}[/{status_color}]"


def _update_messages_panel(layout):
    messages_table = _create_messages_table()
    _populate_messages_table(messages_table)
    layout["messages"].update(
        Panel(
            messages_table,
            title="Messages & Tools",
            border_style="blue",
            padding=(1, 2),
        )
    )


def _create_messages_table():
    return Table(
        show_header=True,
        header_style="bold magenta",
        show_footer=False,
        expand=True,
        box=box.MINIMAL,
        show_lines=True,
        padding=(0, 1),
    )


def _populate_messages_table(messages_table):
    all_messages = _combine_tool_calls_and_messages()
    recent_messages = all_messages[:12]

    for timestamp, msg_type, content in recent_messages:
        wrapped_content = Text(content, overflow="fold")
        messages_table.add_row(timestamp, msg_type, wrapped_content)


def _combine_tool_calls_and_messages():
    all_messages = []

    for timestamp, tool_name, args in message_buffer.tool_calls:
        formatted_args = format_tool_args(args)
        all_messages.append((timestamp, "Tool", f"{tool_name}: {formatted_args}"))

    for timestamp, msg_type, content in message_buffer.messages:
        content_str = str(content) if content else ""
        if len(content_str) > 200:
            content_str = content_str[:197] + "..."
        all_messages.append((timestamp, msg_type, content_str))

    all_messages.sort(key=lambda x: x[0], reverse=True)
    return all_messages


def _update_analysis_panel(layout):
    if message_buffer.current_report:
        layout["analysis"].update(
            Panel(
                Markdown(message_buffer.current_report),
                title="Current Report",
                border_style="green",
                padding=(1, 2),
            )
        )
    else:
        layout["analysis"].update(
            Panel(
                "[italic]Waiting for analysis report...[/italic]",
                title="Current Report",
                border_style="green",
                padding=(1, 2),
            )
        )


def _update_footer(layout, stats_handler, start_time):
    stats_parts = _create_stats_parts(stats_handler, start_time)
    stats_table = _create_stats_table(stats_parts)
    layout["footer"].update(Panel(stats_table, border_style="grey50"))


def _create_stats_parts(stats_handler, start_time):
    agents_completed = sum(1 for status in message_buffer.agent_status.values() if status == "completed")
    agents_total = len(message_buffer.agent_status)
    reports_completed = message_buffer.get_completed_reports_count()
    reports_total = len(message_buffer.report_sections)
    stats_parts = [f"Agents: {agents_completed}/{agents_total}"]

    if stats_handler:
        stats = stats_handler.get_stats()
        stats_parts.append(f"LLM: {stats['llm_calls']}")
        stats_parts.append(f"Tools: {stats['tool_calls']}")
        tokens_str = _create_tokens_str(stats)
        stats_parts.append(tokens_str)

    stats_parts.append(f"Reports: {reports_completed}/{reports_total}")
    if start_time:
        elapsed = time.time() - start_time
        elapsed_str = f"\u23f1 {int(elapsed // 60):02d}:{int(elapsed % 60):02d}"
        stats_parts.append(elapsed_str)
    return stats_parts


def _create_tokens_str(stats):
    if stats["tokens_in"] > 0 or stats["tokens_out"] > 0:
        return f"Tokens: {format_tokens(stats['tokens_in'])}\u2191 {format_tokens(stats['tokens_out'])}\u2193"
    else:
        return "Tokens: --"


def _create_stats_table(stats_parts):
    stats_table = Table(show_header=False, box=None, padding=(0, 2), expand=True)
    stats_table.add_column("Stats", justify="center")
    stats_table.add_row(" | ".join(stats_parts))
    return stats_table
