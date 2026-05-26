# watchlist-news-digest

Reads a YAML watchlist, pulls fundamentals and 24-hour news per ticker, classifies each ticker on six deterministic indicators, and asks an LLM to write a 2-3 sentence observational read on how the news may interact with the indicators. Output is a single HTML file at `digests/YYYY-MM-DD.html` that opens in your browser.

## Not financial advice

This is a research aid. It does not make recommendations.

The directional analysis (whether a stock is "cheap" or "expensive", "bullish" or "bearish", etc.) is deterministic code running on public market data from Yahoo Finance. No AI is involved in those classifications; the buckets are simple thresholds you can read in `orchestrate/profile.py` and reproduce by hand.

The LLM's role is narrative only. It receives the structured profile plus news items and writes 2-3 sentences. Its system prompt prohibits advisory or predictive language:

```
You write 2-3 sentence observational reads on how news may interact with a stock's current profile.

Hard rules:
1. Observational only. Use phrases like "may signal", "could put pressure on", "is consistent with". Never use "buy", "sell", "will go up", "will go down", or any predictive or advisory phrase.
2. If news is not relevant to the ticker, say so plainly in one sentence.
3. Do not invent metrics, dates, or facts not in the input.
4. Do not recommend action. Describe signals, not calls.
```

Every HTML output also renders a disclaimer at the bottom of the digest. Make your own decisions.

## What's NOT in this repo

- The committed `watchlist.yaml` is a mega-cap placeholder (AAPL, MSFT, GOOGL, NVDA, AMZN). If you fork, edit it for your own tickers, or add `watchlist.yaml` to `.gitignore` if you'd rather not check yours in.
- `digests/` is gitignored. Generated reports stay local.
- `.env` is gitignored. The `OPENAI_API_KEY` you set never leaves your machine.

## Architecture

Three directories, each one a layer:

- **`infra/`**: IO and external services. yfinance wrapper, DDGS news wrapper, YAML loader, OpenAI client setup, markdown-to-HTML rendering, browser launch.
- **`orchestrate/`**: deterministic classification. For each ticker, six indicators are computed from yfinance data:
  - `valuation`: cheap / fair / expensive. Percentile of today's trailing P/E against the last 3 years of rolling P/E. Below the 25th percentile = cheap, above the 75th = expensive.
  - `trend`: bullish / mixed / bearish. Today's close vs. 50-day and 200-day moving averages. Above both = bullish, below both = bearish, one of each = mixed.
  - `volume`: normal / unusual. Today's volume vs. trailing 20-day average. Above 1.5× = unusual.
  - `position`: near-low / mid / near-high. Where today's close sits in the 52-week range. Below 20% = near-low, above 80% = near-high.
  - `risk`: low-beta / market / high-beta. Beta bucket: <0.8 / 0.8–1.2 / >1.2.
  - `earnings`: imminent / soon / distant. Days to the next earnings date: <7 / <30 / otherwise.
- **`narrate/`**: the only AI in the system. One OpenAI chat completion per ticker. Receives the profile plus filtered news items, returns 2-3 sentences. Capped at 200 output tokens, temperature 0.3.

`digest.py` is the entrypoint that wires the three layers together.

## Setup

```sh
cp .env.example .env
# add your OPENAI_API_KEY to .env
uv sync
```

## Run

```sh
uv run python digest.py
```

Output lands at `digests/YYYY-MM-DD.html` and opens in your browser.

Without `OPENAI_API_KEY`, the narrative section per ticker renders a placeholder and the rest of the report still works.

## Watchlist

Edit `watchlist.yaml`. yfinance suffixes work for non-US markets: `RELIANCE.BO`, `TCS.NS`, etc.
