from pathlib import Path
from typing import Optional
import typer
from colorama import Fore, Style

def _offer_reports(final_state, graph, ticker, save: Optional[bool] = None, show: Optional[bool] = None, html: Optional[bool] = None):
    should_ask = save is None or show is None
    save_flag = save if should_ask else True
    show_flag = show if should_ask else False

    if save_flag:
        save_path = graph.default_report_path(ticker)
        if should_ask:
            save_path = Path(typer.prompt(
                "Save path (press Enter for default)", default=str(save_path)
            ).strip())
        html_flag = html if should_ask else _yes("Also save as HTML?")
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
            if should_ask:
                _open_page(page)

    if show_flag:
        display_complete_report(final_state)

def _yes(question: str) -> bool:
    return typer.prompt(question, default="Y").strip().upper() in ("Y", "YES", "")
