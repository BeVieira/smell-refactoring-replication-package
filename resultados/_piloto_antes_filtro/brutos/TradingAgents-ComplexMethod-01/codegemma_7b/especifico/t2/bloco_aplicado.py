def update_display(layout, spinner_text=None, stats_handler=None, start_time=None):
    # ... (same code as before)

    # ... (same code as before)

    # Analysis panel showing current report
    if message_buffer.current_report:
        layout["analysis"].update(
            Panel(
                Markdown(message_buffer.current_report),
                title="Current Report",
                border_style="green",
                padding=(1, 2),
            )
        )
    else:
        layout["analysis"].update(
            Panel(
                "[italic]Waiting for analysis report...[/italic]",
                title="Current Report",
                border_style="green",
                padding=(1, 2),
            )
        )

    # Footer with statistics
    # ... (same code as before)

    layout["footer"].update(Panel(stats_table, border_style="grey50"))
