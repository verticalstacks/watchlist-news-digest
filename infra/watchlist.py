"""Load watchlist from YAML."""
from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass
class WatchlistEntry:
    ticker: str
    name: str


def load_watchlist(path: Path = Path("watchlist.yaml")) -> list[WatchlistEntry]:
    data = yaml.safe_load(path.read_text())
    return [WatchlistEntry(**entry) for entry in data]
