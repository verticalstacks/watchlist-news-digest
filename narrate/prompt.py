"""Prompt templates. Observational framing baked in."""
from infra.news import NewsItem
from infra.watchlist import WatchlistEntry
from orchestrate.profile import Profile

SYSTEM_PROMPT = """You write 2-3 sentence observational reads on how news may interact with a stock's current profile.

Hard rules:
1. Observational only. Use phrases like "may signal", "could put pressure on", "is consistent with". Never use "buy", "sell", "will go up", "will go down", or any predictive or advisory phrase.
2. If news is not relevant to the ticker, say so plainly in one sentence.
3. Do not invent metrics, dates, or facts not in the input.
4. Do not recommend action. Describe signals, not calls."""


def build_user_prompt(
    entry: WatchlistEntry,
    profile: Profile,
    news: list[NewsItem],
    recent_change_pct: float,
) -> str:
    pe_part = (
        f"PE {profile.pe:.1f} at {profile.pe_percentile:.0f}th pct of 3y"
        if profile.pe_percentile is not None
        else "PE unknown"
    )
    beta_part = f"beta {profile.beta:.2f}" if profile.beta is not None else "beta unknown"
    earnings_part = (
        f"{profile.days_to_earnings}d to next earnings"
        if profile.days_to_earnings is not None
        else "no earnings date"
    )

    profile_block = (
        f"Ticker: {entry.ticker} ({entry.name})\n"
        f"Profile:\n"
        f"  valuation: {profile.valuation} ({pe_part})\n"
        f"  trend:     {profile.trend} (price {profile.price:.2f})\n"
        f"  volume:    {profile.volume}\n"
        f"  position:  {profile.position} (52w {profile.range_low:.2f}-{profile.range_high:.2f})\n"
        f"  risk:      {profile.risk} ({beta_part})\n"
        f"  earnings:  {profile.earnings} ({earnings_part})\n"
        f"Recent 5-day change: {recent_change_pct:+.2f}%"
    )

    if not news:
        news_block = "Today's news: no relevant items in the 24h window."
    else:
        lines = [f"- [{n.source}] {n.title}: {n.body[:200]}" for n in news[:5]]
        news_block = "Today's news (filtered for relevance):\n" + "\n".join(lines)

    return (
        profile_block
        + "\n\n"
        + news_block
        + "\n\nWrite 2-3 sentences observational read on how this news may interact with this profile. If news is irrelevant, say so plainly."
    )
