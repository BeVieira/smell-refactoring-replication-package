import typer
from pathlib import Path
from rich.console import Console

console = Console()

def _yes(prompt):
    return typer.prompt(prompt, default="Y").strip().upper() in ("Y", "YES", "")

def _open_page(page):
    import webbrowser
    webbrowser.open(page.as_uri())

def _offer_reports(final_state, graph, ticker, save=None, show=None, html=None):
    """Save the report tree and show it; ``save``/``show``/``html`` answer the questions when given.

    A saved report includes the HTML page unless ``html`` is False. Someone
    answering the save question at the prompt is also asked about the page and
    offered to open it; a run whose flags answer the save question asks neither.
    """
    asked = save is None
    if asked:
        save = _yes("Save report?")

    if save:
        save_path = graph.default_report_path(ticker)
        if asked:
            save_path = Path(typer.prompt(
                "Save path (press Enter for default)", default=str(save_path)
            ).strip())

        if html is None:
            html = _yes("Also save it as an HTML page?") if asked else True

        try:
            report_file = graph.save_reports(final_state, ticker, save_path, html=html)
            console.print(f"\n[green]✓ Report saved to:[/green] {save_path.resolve()}")
            console.print(f"  [dim]Complete report:[/dim] {report_file.name}")
            if html:
                page = (save_path / "complete_report.html").resolve()
                console.print(f"  [dim]HTML report:[/dim] {page.name}")
                if asked:
                    _open_page(page)
        except Exception as e:
            console.print(f"[red]Error saving report: {e}[/red]")

    if show is None:
        show = _yes("\nDisplay full report on screen?")

    if show:
        display_complete_report(final_state)
