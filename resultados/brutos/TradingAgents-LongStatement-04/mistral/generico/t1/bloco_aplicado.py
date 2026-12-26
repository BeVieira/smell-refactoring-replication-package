import os
import pathlib

def safe_path_join(*paths):
    return pathlib.Path(*paths).resolve()

def _run_directory(config: dict, ticker: str, trade_date: str) -> pathlib.Path:
    results_dir = config["results_dir"]
    ticker_path = safe_ticker_component(ticker)
    return safe_path_join(results_dir, ticker_path, trade_date)

def safe_ticker_component(ticker: str) -> str:
    if ticker == "..":
        raise ValueError("Invalid ticker: '..' is not allowed.")
    return ticker
