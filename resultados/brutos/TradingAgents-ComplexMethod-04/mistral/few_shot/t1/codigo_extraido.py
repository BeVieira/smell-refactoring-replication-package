def _offer_reports(final_state, graph, ticker, save=None, show=None, html=None):
    asked_save = save is None
    asked_show = show is None

    save_answer = asked_save and typer.prompt("Save report?", default="Y").strip().upper() in ("Y", "YES", "")
    save_path = graph.default_report_path(ticker) if asked_save else None
    save_path = Path(typer.prompt(
        "Save path (press Enter for default)", default=str(save_path)
    ).strip()) if save_path else None

    html_answer = asked_save and _yes("Also save it as an HTML page?") if asked_save else True

    saved = False
    if save_path:
        try:
            report_file = graph.save_reports(final_state, ticker, save_path, html=html_answer)
            saved = True
            console.print(f"\n[green]✓ Report saved to:[/green] {save_path.resolve()}")
            console.print(f"  [dim]Complete report:[/dim] {report_file.name}")
        except Exception as e:
            console.print(f"[red]Error saving report: {e}[/red]")

        if saved and html:
            page = (save_path / "complete_report.html").resolve()
            console.print(f"  [dim]HTML report:[/dim] {page.name}")
            if asked_show:
                _open_page(page)

    show_answer = asked_show and typer.prompt("\nDisplay full report on screen?", default="Y").strip().upper() in ("Y", "YES", "")
    if show_answer:
        display_complete_report(final_state)
