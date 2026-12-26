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
    return progress_table

def create_status_spinner(status):
    status_colors = {
        "pending": "yellow",
        "in_progress": "cyan",
        "completed": "green",
        "error": "red",
    }
    spinner = Spinner(
        "dots", text="[blue]in_progress[/blue]", style="bold cyan"
    ) if status == "in_progress" else Text(f"[{status_colors[status]}]{status}[/{status_colors[status]}]")
    return spinner

def create_progress_row(team, agents, status):
    first_agent = agents[0]
    spinner = create_status_spinner(status)
    progress_table.add_row(team, first_agent, spinner)

    for agent in agents[1:]:
        spinner = create_status_spinner(status)
        progress_table.add_row("", agent, spinner)

def update_display(
    layout,
    spinner_text=None,
    stats_handler=None,
    start_time=None,
    message_buffer=None,
):
    welcome_panel = create_welcome_panel()
    layout["header"].update(welcome_panel)

    progress_table = create_progress_table()

    all_teams = {
        "Analyst Team": ["Market Analyst", "Sentiment Analyst", "News Analyst", "Fundamentals Analyst"],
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

    for team, agents in teams.items():
        create_progress_row(team, agents, message_buffer.agent_status.get(first_agent, "pending"))

    layout["progress"].update(Panel(progress_table, title="Progress", border_style="cyan", padding=(1, 2)))

    # ... (the rest of the code remains the same)
