"""DDGS wrapper for news search."""
from dataclasses import dataclass

from ddgs import DDGS
from ddgs.exceptions import DDGSException


@dataclass
class NewsItem:
    title: str
    body: str
    url: str
    source: str
    date: str


def fetch_news(query: str, max_results: int = 20, timelimit: str = "d") -> list[NewsItem]:
    """timelimit: d=day, w=week, m=month."""
    try:
        with DDGS() as ddgs:
            results = list(ddgs.news(query=query, max_results=max_results, timelimit=timelimit))
    except DDGSException:
        return []
    return [_to_item(r) for r in results]


def fetch_news_for_ticker(name: str, ticker: str, max_results: int = 10) -> list[NewsItem]:
    """Per-ticker news. Tries 24h window first, falls back to 7 days."""
    query = f"{name} {ticker} stock"
    items = fetch_news(query, max_results=max_results, timelimit="d")
    if not items:
        items = fetch_news(query, max_results=max_results, timelimit="w")
    return items


def _to_item(r: dict) -> NewsItem:
    return NewsItem(
        title=r.get("title", ""),
        body=r.get("body", ""),
        url=r.get("url", ""),
        source=r.get("source", ""),
        date=r.get("date", ""),
    )
