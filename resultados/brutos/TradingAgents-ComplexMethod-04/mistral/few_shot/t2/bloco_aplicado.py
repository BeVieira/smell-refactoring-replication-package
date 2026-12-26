def _offer_reports(final_state, graph, ticker, save=None, show=None, html=None):
    options = {"save": save is not None, "show": show is not None}
    answers = {key: typer.prompt(f"{key}?", default="Y").strip().upper() in ("Y", "YES", "") for key in options}

    save_path = graph.default_report_path(ticker) if options["save"] else None
    save_path = Path(typer.prompt(
        "Save path (press Enter for default)", default=str(save_path)
    ).strip()) if save_path else None

    html_answer = options["save"] and _yes("Also save it as an HTML page?") if options["save"] else True

    saved, report_file = graph.save_reports(final_state, ticker, save_path, html=html_answer) if options["save"] else (False, None)

    console_print = console.print if options["show"] else lambda *args: None

    if saved:
        console_print(f"\n[green]✓ Report saved to:[/green] {save_path.resolve()}")
        console_print(f"  [dim]Complete report:[/dim] {report_file.name}")

        page = (save_path / "complete_report.html").resolve()
        console_print(f"  [dim]HTML report:[/dim] {page.name}")
        if options["show"]:
            _open_page(page)

    console_print(f"\nDisplay full report on screen? {('[green]✓' if answers['show'] else '[red]X')}")

def _yes(question):
    return typer.confirm(question, default=True)
