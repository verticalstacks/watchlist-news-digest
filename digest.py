"""Entrypoint: load watchlist, fetch news + prices, classify, narrate, render."""
from datetime import date

from infra.llm_client import get_client
from infra.news import fetch_news_for_ticker
from infra.prices import TickerSnapshot, fetch_snapshot
from infra.render import render_html, write_and_open
from infra.watchlist import load_watchlist
from narrate.call import narrate
from narrate.prompt import build_user_prompt
from orchestrate.profile import Profile, build_profile

DISCLAIMER = (
    "**Not financial advice.** Decision support only. Nothing here predicts price "
    "movement or instructs you to buy or sell. Make your own informed decisions."
)


def main() -> None:
    watchlist = load_watchlist()
    print(f"{len(watchlist)} tickers loaded")

    client = get_client()
    if client is None:
        print("OPENAI_API_KEY not set; narrative sections will be skipped")

    sections = []
    for entry in watchlist:
        try:
            snap = fetch_snapshot(entry.ticker)
            profile = build_profile(snap)
            news = fetch_news_for_ticker(entry.name, entry.ticker)
            print(f"  {entry.ticker} ({len(news)} news)")
            change_pct = recent_change_pct(snap)
            user_prompt = build_user_prompt(entry, profile, news, change_pct)
            narrative = narrate(client, user_prompt)
        except Exception as e:
            sections.append(f"## {entry.name} ({entry.ticker})\n\n_failed: {e}_\n")
            continue

        sections.append(_render_section(entry.name, entry.ticker, profile, narrative, news))

    body = (
        f"# Watchlist Digest — {date.today().isoformat()}\n\n"
        + "\n---\n\n".join(sections)
        + f"\n\n---\n\n<div class='disclaimer'>\n\n{DISCLAIMER}\n\n</div>\n"
    )
    path = write_and_open(render_html(body))
    print(f"wrote {path}")


def recent_change_pct(snap: TickerSnapshot) -> float:
    close = snap.history["Close"]
    if len(close) < 6:
        return 0.0
    return float((close.iloc[-1] / close.iloc[-6] - 1) * 100)


def _render_section(name: str, ticker: str, profile: Profile, narrative: str, news) -> str:
    section = (
        f"## {name} <span class='ticker-badge'>{ticker}</span>\n\n"
        f"<div class='profile'>\n\n{_format_profile(profile)}\n\n</div>\n\n"
        f"{narrative}\n\n"
    )
    if news:
        section += "**Relevant news:**\n\n"
        for n in news[:3]:
            section += f"- [{n.title}]({n.url}) — *{n.source}*\n"
        section += "\n"
    return section


def _format_profile(p: Profile) -> str:
    lines = [
        f"valuation  {p.valuation}"
        + (f"  (PE {p.pe:.1f}, {p.pe_percentile:.0f}th pct of 3y)" if p.pe_percentile is not None else ""),
        f"trend      {p.trend}"
        + (f"  (price {p.price:.2f}, MA50 {p.ma50:.2f}, MA200 {p.ma200:.2f})" if p.ma50 and p.ma200 else ""),
        f"volume     {p.volume}"
        + (f"  ({p.volume_today:,} vs 20d avg {p.volume_avg20:,.0f})" if p.volume_avg20 else ""),
        f"position   {p.position}  (52w {p.range_low:.2f}-{p.range_high:.2f})",
        f"risk       {p.risk}" + (f"  (beta {p.beta:.2f})" if p.beta is not None else ""),
        f"earnings   {p.earnings}"
        + (f"  ({p.days_to_earnings}d)" if p.days_to_earnings is not None else ""),
    ]
    return "```\n" + "\n".join(lines) + "\n```"


if __name__ == "__main__":
    main()
