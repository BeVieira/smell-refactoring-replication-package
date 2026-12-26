def _offer_reports(final_state, graph, ticker, save=None, show=None, html=None):
    """Save the report tree and show it."""

    def save_report(save_path, html):
        try:
            report_file = graph.save_reports(final_state, ticker, save_path, html=html)
            console.print(f"\n[green]✓ Report saved to:[/green] {save_path.resolve()}")
            console.print(f"  [dim]Complete report:[/dim] {report_file.name}")
            return report_file
        except Exception as e:
            console.print(f"[red]Error saving report: {e}[/red]")
            return None

    def display_report(report_file):
        if report_file:
            display_complete_report(final_state)

    asked = save is None
    if asked:
        save = typer.prompt("Save report?", default="Y").strip().upper() in ("Y", "YES", "")
    if save:
        save_path = graph.default_report_path(ticker)
        if asked:
            save_path = Path(typer.prompt(
                "Save path (press Enter for default)", default=str(save_path)
            ).strip())
        report_file = save_report(save_path, html)
        if report_file and html:
            page = (save_path / "complete_report.html").resolve()
            console.print(f"  [dim]HTML report:[/dim] {page.name}")
            if asked:
                _open_page(page)

    if show is None:
        show = typer.prompt("\nDisplay full report on screen?", default="Y").strip().upper() in ("Y", "YES", "")
    if show:
        display_report(report_file)
