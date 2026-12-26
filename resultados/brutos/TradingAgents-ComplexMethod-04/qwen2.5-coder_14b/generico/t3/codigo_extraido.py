import typer
from pathlib import Path
from rich.console import Console

console = Console()

def _yes(prompt):
    return typer.prompt(prompt, default="Y").strip().upper() in ("Y", "YES", "")

def _open_page(page):
    import webbrowser
    webbrowser.open(page.as_uri())

def _ask_save_path(default_path):
    return Path(typer.prompt(
        "Save path (press Enter for default)", default=str(default_path)
    ).strip())

def _ask_save_html():
    return _yes("Also save it as an HTML page?")

def _save_report(graph, ticker, save_path, html):
    try:
        report_file = graph.save_reports(ticker, save_path, html=html)
        console.print(f"\n[green]✓ Report saved to:[/green] {save_path.resolve()}")
        console.print(f"  [dim]Complete report:[/dim] {report_file.name}")
        if html:
            page = (save_path / "complete_report.html").resolve()
            console.print(f"  [dim]HTML report:[/dim] {page.name}")
            return page
    except Exception as e:
        console.print(f"[red]Error saving report: {e}[/red]")
    return None

def _handle_save(final_state, graph, ticker, save=None, asked=True):
    if save is None:
        save = _yes("Save report?")

    if save:
        save_path = graph.default_report_path(ticker)
        if asked:
            save_path = _ask_save_path(save_path)

        html = _ask_save_html() if asked else True

        page = _save_report(graph, ticker, save_path, html)
        if asked and page:
            _open_page(page)

    return save

def _handle_show(final_state, show=None):
    if show is None:
        show = _yes("\nDisplay full report on screen?")

    if show:
        display_complete_report(final_state)

def _offer_reports(final_state, graph, ticker, save=None, show=None, html=None):
    """Save the report tree and show it; ``save``/``show``/``html`` answer the questions when given.

    A saved report includes the HTML page unless ``html`` is False. Someone
    answering the save question at the prompt is also asked about the page and
    offered to open it; a run whose flags answer the save question asks neither.
    """
    asked = save is None
    save = _handle_save(final_state, graph, ticker, save, asked)

    _handle_show(final_state, show)
