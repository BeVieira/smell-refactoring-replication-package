def _offer_reports(final_state, graph, ticker, save=None, show=None, html=None):
    """Save the report tree and show it; ``save``/``show``/``html`` answer the questions when given.

    A saved report includes the HTML page unless ``html`` is False. Someone
    answering the save question at the prompt is also asked about the page and
    offered to open it; a run whose flags answer the save question asks neither.
    """
    asked = save is None
    if asked:
        save = _prompt_yes_no("Save report?", default="Y")
    if save:
        save_path = _get_save_path(graph, ticker, asked)
        html = _get_html_option(html, asked)
        _save_report(final_state, graph, ticker, save_path, html)

    if show is None:
        show = _prompt_yes_no("\nDisplay full report on screen?", default="Y")
    if show:
        display_complete_report(final_state)

def _prompt_yes_no(prompt, default):
    return typer.prompt(prompt, default=default).strip().upper() in ("Y", "YES", "")

def _get_save_path(graph, ticker, asked):
    save_path = graph.default_report_path(ticker)
    if asked:
        save_path = Path(typer.prompt(
            "Save path (press Enter for default)", default=str(save_path)
        ).strip())
    return save_path

def _get_html_option(html, asked):
    if html is None:
        html = _yes("Also save it as an HTML page?") if asked else True
    return html

def _save_report(final_state, graph, ticker, save_path, html):
    saved = False
    try:
        report_file = graph.save_reports(final_state, ticker, save_path, html=html)
        saved = True
        console.print(f"\n[green]✓ Report saved to:[/green] {save_path.resolve()}")
        console.print(f"  [dim]Complete report:[/dim] {report_file.name}")
    except Exception as e:
        console.print(f"[red]Error saving report: {e}[/red]")
    if saved and html:
        page = (save_path / "complete_report.html").resolve()
        console.print(f"  [dim]HTML report:[/dim] {page.name}")
        if asked:
            _open_page(page)
