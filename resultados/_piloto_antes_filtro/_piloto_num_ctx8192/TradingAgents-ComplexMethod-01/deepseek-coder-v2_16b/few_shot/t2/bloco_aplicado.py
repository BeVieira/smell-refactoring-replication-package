def update_display(layout, spinner_text=None, stats_handler=None, start_time=None):
    def _create_header():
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

    def _create_progress_table(teams):
        progress_table = Table(
            show_header=True,
            header_style="bold magenta",
            show_footer=False,
            box=box.SIMPLE_HEAD,
            title=None,
            padding=(0, 2),
            expand=True,
        )
        progress_table.add_column("Team", style="cyan", justify="center", width=20)
        progress_table.add_column("Agent", style="green", justify="center", width=20)
        progress_table.add_column("Status", style="yellow", justify="center", width=20)

        for team, agents in teams.items():
            first_agent = agents[0]
            status = message_buffer.agent_status.get(first_agent, "pending")
            status_cell = _get_status_cell(status)
            progress_table.add_row(team, first_agent, status_cell)

            for agent in agents[1:]:
                status = message_buffer.agent_status.get(agent, "pending")
                status_cell = _get_status_cell(status)
                progress_table.add_row("", agent, status_cell)

            progress_table.add_row("─" * 20, "─" * 20, "─" * 20, style="dim")

        layout["progress"].update(
            Panel(progress_table, title="Progress", border_style="cyan", padding=(1, 2))
        )

    def _get_status_cell(status):
        if status == "in_progress":
            spinner = Spinner("dots", text="[blue]in_progress[/blue]", style="bold cyan")
            return spinner
        else:
            status_color = {
                "pending": "yellow",
                "completed": "green",
                "error": "red",
            }.get(status, "white")
            return f"[{status_color}]{status}[/{status_color}]"

    def _create_messages_table(all_messages):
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
        messages_table.add_column("Content", style="white", no_wrap=False, ratio=1)

        for timestamp, msg_type, content in all_messages:
            wrapped_content = Text(content, overflow="fold")
            messages_table.add_row(timestamp, msg_type, wrapped_content)

        layout["messages"].update(
            Panel(
                messages_table,
                title="Messages & Tools",
                border_style="blue",
                padding=(1, 2),
            )
        )

    def _create_analysis_panel():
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

    def _create_stats_table(agents_completed, agents_total, reports_completed, reports_total, stats_parts):
        stats_table = Table(show_header=False, box=None, padding=(0, 2), expand=True)
        stats_table.add_column("Stats", justify="center")
        stats_table.add_row(" | ".join(stats_parts))

        layout["footer"].update(Panel(stats_table, border_style="grey50"))

    _create_header()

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

    teams = {}
    for team, agents in all_teams.items():
        active_agents = [a for a in agents if a in message_buffer.agent_status]
        if active_agents:
            teams[team] = active_agents

    _create_progress_table(teams)

    all_messages = []

    for timestamp, tool_name, args in message_buffer.tool_calls:
        formatted_args = format_tool_args(args)
        all_messages.append((timestamp, "Tool", f"{tool_name}: {formatted_args}"))

    for timestamp, msg_type, content in message_buffer.messages:
        content_str = str(content) if content else ""
        if len(content_str) > 200:
            content_str = content_str[:197] + "..."
        all_messages.append((timestamp, msg_type, content_str))

    max_messages = 12
    recent_messages = all_messages[:max_messages]

    _create_messages_table(recent_messages)

    _create_analysis_panel()

    agents_completed = sum(
        1 for status in message_buffer.agent_status.values() if status == "completed"
    )
    agents_total = len(message_buffer.agent_status)

    reports_completed = message_buffer.get_completed_reports_count()
    reports_total = len(message_buffer.report_sections)

    stats_parts = [f"Agents: {agents_completed}/{agents_total}"]

    if stats_handler:
        stats = stats_handler.get_stats()
        stats_parts.append(f"LLM: {stats['llm_calls']}")
        stats_parts.append(f"Tools: {stats['tool_calls']}")

        if stats["tokens_in"] > 0 or stats["tokens_out"] > 0:
            tokens_str = f"Tokens: {format_tokens(stats['tokens_in'])}\u2191 {format_tokens(stats['tokens_out'])}\u2193"
        else:
            tokens_str = "Tokens: --"
        stats_parts.append(tokens_str)

    stats_parts.append(f"Reports: {reports_completed}/{reports_total}")

    if start_time:
        elapsed = time.time() - start_time
        elapsed_str = f"\u23f1 {int(elapsed // 60):02d}:{int(elapsed % 60):02d}"
        stats_parts.append(elapsed_str)

    _create_stats_table(agents_completed, agents_total, reports_completed, reports_total, stats_parts)
