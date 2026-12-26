from pathlib import Path

def _offer_reports(final_state, graph, ticker, save=None, show=None, html=None):
    """Save and display the report."""

    save_report(final_state, graph, ticker, save, html)
    display_report(final_state, show)

def save_report(final_state, graph, ticker, save=None, html=None):
    """Save the report."""

    asked = save is None
    save = typer.prompt("Save report?", default="Y").strip().upper() in ("Y", "YES", "") if asked else save
    if save:
        save_path = graph.default_report_path(ticker)
        save_path = Path(typer.prompt(
            "Save path (press Enter for default)", default=str(save_path)
        ).strip())
        html = _yes("Also save it as an HTML page?") if asked else html
        graph.save_reports(final_state, ticker, save_path, html=html)

def display_report(final_state, show=None):
    """Display the report."""

    show = typer.prompt("\nDisplay full report on screen?", default="Y").strip().upper() in ("Y", "YES", "") if show is None else show
    if show:
        display_complete_report(final_state)
