def update_display(layout, spinner_text=None, stats_handler=None, start_time=None):
    def create_panel(title, border_style, content):
        return Panel(content, title=title, border_style=border_style, padding=(1, 2))

    def create_table(title=None, header_style=None, show_lines=True):
        table = Table(show_header=True, header_style=header_style, show_footer=False, expand=True, box=box.SIMPLE_HEAD if show_lines else box.MINIMAL)
        if title:
            table.title = title
        return table

    def create_spinner(status):
        return Spinner("dots", text=f"[blue]{status}[/blue]", style="bold cyan") if status == "in_progress" else f"[{status_color}]{status}[/{status_color}]"

    def create_stats_table(stats_parts):
        table = Table(show_header=False, box=None, padding=(0, 2), expand=True)
        table.add_column("Stats", justify="center")
        table.add_row(" | ".join(stats_parts))
        return table

    def format_stats(agents_completed, agents_total, reports_completed, reports_total, start_time):
        stats_parts = [f"Agents: {agents_completed}/{agents_total}"]
        if stats_handler:
            stats = stats_handler.get_stats()
            stats_parts.append(f"LLM: {stats['llm_calls']}")
            stats_parts.append(f"Tools: {stats['tool_calls']}")
            stats_parts.append(f"Tokens: {format_tokens(stats['tokens_in'])}\u2191 {format_tokens(stats['tokens_out'])}" if stats["tokens_in"] > 0 or stats["tokens_out"] > 0 else "Tokens: --")
        stats_parts.append(f"Reports: {reports_completed}/{reports_total}")
        if start_time:
            elapsed = time.time() - start_time
            elapsed_str = f"\u23f1 {int(elapsed // 60):02d}:{int(elapsed % 60):02d}"
            stats_parts.append(elapsed_str)
        return create_stats_table(stats_parts)

    def format_messages(all_messages):
        messages_table = create_table("Messages & Tools", "magenta", True)
        messages_table.add_column("Time", style="cyan", width=8, justify="center")
        messages_table.add_column("Type", style="green", width=10, justify="center")
        messages_table.add_column("Content", style="white", no_wrap=False, ratio=1)

        max_messages = 12
        recent_messages = all_messages[:max_messages]

        for timestamp, msg_type, content in recent_messages:
            wrapped_content = Text(content, overflow="fold")
            messages_table.add_row(timestamp, msg_type, wrapped_content)

        return create_panel("Messages & Tools", "blue", messages_table)

    layout["header"].update(create_panel("Welcome to TradingAgents", "green", "[bold green]Welcome to TradingAgents CLI[/bold green]\n[dim]© [Tauric Research](https://github.com/TauricResearch)[/dim]"))

    progress_table = create_table("Progress", "cyan", True)
    progress_table.add_column("Team", style="cyan", justify="center", width=20)
    progress_table.add_column("Agent", style="green", justify="center", width=20)
    progress_table.add_column("Status", style="yellow", justify="center", width=20)

    teams = {}
    for team, agents in all_teams.items():
        active_agents = [a for a in agents if a in message_buffer.agent_status]
        if active_agents:
            teams[team] = active_agents

    for team, agents in teams.items():
        for agent in agents:
            status = message_buffer.agent_status.get(agent, "pending")
            status_cell = create_spinner(status)
            progress_table.add_row(team, agent, status_cell)
        progress_table.add_row("─" * 20, "─" * 20, "─" * 20, style="dim")

    layout["progress"].update(create_panel("Progress", "cyan", progress_table))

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

    layout["messages"].update(format_messages(all_messages))

    if message_buffer.current_report:
        layout["analysis"].update(create_panel("Current Report", "green", Markdown(message_buffer.current_report)))
    else:
        layout["analysis"].update(create_panel("Current Report", "green", "[italic]Waiting for analysis report...[/italic]"))

    agents_completed = sum(1 for status in message_buffer.agent_status.values() if status == "completed")
    agents_total = len(message_buffer.agent_status)
    reports_completed = message_buffer.get_completed_reports_count()
    reports_total = len(message_buffer.report_sections)

    layout["footer"].update(create_panel("Stats", "grey50", format_stats(agents_completed, agents_total, reports_completed, reports_total, start_time)))
