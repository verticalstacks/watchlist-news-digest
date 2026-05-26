"""yfinance wrapper: info + 3y history per ticker."""
from dataclasses import dataclass

import pandas as pd
import yfinance as yf


@dataclass
class TickerSnapshot:
    ticker: str
    info: dict
    history: pd.DataFrame


def fetch_snapshot(ticker: str) -> TickerSnapshot:
    t = yf.Ticker(ticker)
    return TickerSnapshot(ticker=ticker, info=t.info, history=t.history(period="3y"))
