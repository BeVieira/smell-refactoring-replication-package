def _offer_reports(final_state, graph, ticker, save: Optional[bool] = None, show: Optional[bool] = None, html: Optional[bool] = None):
    options = {
        'save': save if save is not None else True,
        'show': show if show is not None else False,
        'html': html if html is not None else False
    }

    save_path = graph.default_report_path(ticker)
    save_path = Path(typer.prompt(
        "Save path (press Enter for default)", default=str(save_path)
    ).strip()) if options['save'] else save_path

    html_flag = options['html'] if options['save'] else _yes("Also save as HTML?")
    saved = False
    try:
        report_file = graph.save_reports(final_state, ticker, save_path, html=html_flag)
        saved = True
        console.print(f"{Fore.GREEN}✓ Report saved to: {Style.BRIGHT}[/green]{save_path.resolve()}")
        console.print(f"  {Fore.DIM}Complete report:[/dim] {report_file.name}")
    except Exception as e:
        console.print(f"{Fore.RED}Error saving report: {e}[/red]")

    if saved and html_flag:
        page = (save_path / "complete_report.html").resolve()
        console.print(f"  {Fore.DIM}HTML report:[/dim] {page.name}")
        if options['show']:
            _open_page(page)

    if options['show']:
        display_complete_report(final_state)

def _yes(question: str) -> bool:
    return typer.prompt(question, default="Y").strip().upper() in ("Y", "YES", "")
