def _offer_reports(final_state, graph, ticker, save=None, show=None, html=None):
    should_save = save is None
    save_path = _get_save_path(should_save, graph, ticker)
    should_html = html is None
    save_report = should_save and _ask_save(save_path)
    save_and_display_report(save_report, save_path, graph, ticker, html, should_html)
    should_display = show is None
    display_report = should_display and _ask_display()
    display_complete_report(final_state) if display_report else None

def _get_save_path(should_save, graph, ticker):
    if should_save:
        save_path = typer.prompt("Save path (press Enter for default)", default=str(graph.default_report_path(ticker))).strip()
        save_path = Path(save_path)
    return save_path

def _ask_save(save_path):
    save = typer.prompt("Save report?", default="Y").strip().upper() in ("Y", "YES", "")
    return save

def _ask_display():
    return typer.prompt("\nDisplay full report on screen?", default="Y").strip().upper() in ("Y", "YES", "")

def save_and_display_report(save_report, save_path, graph, ticker, html, should_html):
    if save_report:
        try:
            report_file = graph.save_reports(final_state, ticker, save_path, html=html)
            console.print(f"\n[green]✓ Report saved to:[/green] {save_path.resolve()}")
            console.print(f"  [dim]Complete report:[/dim] {report_file.name}")
        except Exception as e:
            console.print(f"[red]Error saving report: {e}[/red]")
        if should_html:
            page = (save_path / "complete_report.html").resolve()
            console.print(f"  [dim]HTML report:[/dim] {page.name}")
            _open_page(page)
