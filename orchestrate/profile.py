"""Deterministic classification per ticker. No AI."""
from dataclasses import dataclass
from datetime import datetime

import pandas as pd

from infra.prices import TickerSnapshot


@dataclass
class Profile:
    valuation: str
    trend: str
    volume: str
    position: str
    risk: str
    earnings: str
    pe: float | None
    pe_percentile: float | None
    price: float
    ma50: float | None
    ma200: float | None
    volume_today: int
    volume_avg20: float | None
    range_low: float
    range_high: float
    beta: float | None
    days_to_earnings: int | None


def classify_valuation(pe_today: float | None, pe_history: pd.Series) -> tuple[str, float | None]:
    if pe_today is None or pe_history.empty:
        return "unknown", None
    pct = float((pe_history < pe_today).mean() * 100)
    if pct < 25:
        return "cheap", pct
    if pct > 75:
        return "expensive", pct
    return "fair", pct


def classify_trend(price: float, ma50: float | None, ma200: float | None) -> str:
    if ma50 is None or ma200 is None:
        return "unknown"
    above_50, above_200 = price > ma50, price > ma200
    if above_50 and above_200:
        return "bullish"
    if not above_50 and not above_200:
        return "bearish"
    return "mixed"


def classify_volume(today: int, avg20: float | None) -> str:
    if not avg20:
        return "unknown"
    return "unusual" if today > 1.5 * avg20 else "normal"


def classify_position(price: float, low: float, high: float) -> str:
    if high <= low:
        return "mid"
    pct = (price - low) / (high - low)
    if pct < 0.2:
        return "near-low"
    if pct > 0.8:
        return "near-high"
    return "mid"


def classify_risk(beta: float | None) -> str:
    if beta is None:
        return "unknown"
    if beta < 0.8:
        return "low-beta"
    if beta > 1.2:
        return "high-beta"
    return "market"


def classify_earnings(ts: int | None) -> tuple[str, int | None]:
    if not ts:
        return "distant", None
    days = (datetime.fromtimestamp(ts) - datetime.now()).days
    if days < 0:
        return "distant", days
    if days < 7:
        return "imminent", days
    if days < 30:
        return "soon", days
    return "distant", days


def build_profile(snap: TickerSnapshot) -> Profile:
    info = snap.info
    hist = snap.history
    if hist.empty:
        raise ValueError(f"no price history for {snap.ticker}")

    price = float(hist["Close"].iloc[-1])
    ma50 = _last_mean(hist["Close"], 50)
    ma200 = _last_mean(hist["Close"], 200)
    volume_today = int(hist["Volume"].iloc[-1])
    volume_avg20 = _last_mean(hist["Volume"], 20)

    pe_today = info.get("trailingPE")
    eps = info.get("trailingEps")
    # PE history holds EPS constant at today's value, so the percentile reflects
    # relative price movement (the dominant signal). True historical EPS would
    # need .income_stmt, which is flaky in yfinance.
    pe_history = (hist["Close"] / eps) if (pe_today and eps) else pd.Series(dtype=float)
    valuation, pe_pct = classify_valuation(pe_today, pe_history)

    low52 = float(info.get("fiftyTwoWeekLow") or hist["Close"].min())
    high52 = float(info.get("fiftyTwoWeekHigh") or hist["Close"].max())
    beta = info.get("beta")
    earn_class, days = classify_earnings(info.get("earningsTimestamp"))

    return Profile(
        valuation=valuation,
        trend=classify_trend(price, ma50, ma200),
        volume=classify_volume(volume_today, volume_avg20),
        position=classify_position(price, low52, high52),
        risk=classify_risk(beta),
        earnings=earn_class,
        pe=pe_today,
        pe_percentile=pe_pct,
        price=price,
        ma50=ma50,
        ma200=ma200,
        volume_today=volume_today,
        volume_avg20=volume_avg20,
        range_low=low52,
        range_high=high52,
        beta=beta,
        days_to_earnings=days,
    )


def _last_mean(series: pd.Series, window: int) -> float | None:
    if len(series) < window:
        return None
    return float(series.rolling(window).mean().iloc[-1])
