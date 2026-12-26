def _offer_reports(final_state, graph, ticker, save=None, show=None, html=None):
    """Save the report tree and show it."""
    save = _handle_save_question(save)
    if save:
        save_path = graph.default_report_path(ticker)
        save_path = _handle_save_path_question(save_path)
        html = _handle_html_question(save, html)
        graph.save_reports(final_state, ticker, save_path, html=html)
        _display_report_success(save_path)

    if show is None:
        show = typer.prompt("\nDisplay full report on screen?", default="Y").strip().upper() in ("Y", "YES", "")
    if show:
        display_complete_report(final_state)


def _handle_save_question(save):
    if save is None:
        save = typer.prompt("Save report?", default="Y").strip().upper() in ("Y", "YES", "")
    return save


def _handle_save_path_question(save_path):
    if save_path is None:
        save_path = Path(typer.prompt(
            "Save path (press Enter for default)", default=str(save_path)
        ).strip())
    return save_path


def _handle_html_question(save, html):
    if html is None:
        html = _yes("Also save it as an HTML page?") if save else True
    return html


def _display_report_success(save_path):
    console.print(f"\n[green]✓ Report saved to:[/green] {save_path.resolve()}")
    console.print(f"  [dim]Complete report:[/dim] {save_path.resolve().name}")
    if html:
        page = (save_path / "complete_report.html").resolve()
        console.print(f"  [dim]HTML report:[/dim] {page.name}")
        _open_page(page)
