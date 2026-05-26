"""Markdown to styled HTML, write to digests/, open browser."""
import webbrowser
from datetime import date
from pathlib import Path

import markdown as md

_STYLE = """
body { font-family: -apple-system, system-ui, sans-serif; max-width: 900px;
       margin: 2rem auto; padding: 0 1rem; background: #0d1117; color: #c9d1d9;
       line-height: 1.6; }
h1 { color: #f0f6fc; border-bottom: 2px solid #30363d; padding-bottom: .5rem; }
h2 { color: #58a6ff; margin-top: 2.5rem; }
hr { border: 0; border-top: 1px solid #30363d; margin: 2rem 0; }
a { color: #58a6ff; }
.ticker-badge { display: inline-block; background: #1f6feb; color: white;
                padding: 2px 10px; border-radius: 4px; font-weight: 600;
                font-size: 0.75em; vertical-align: middle; margin-left: .4rem; }
.profile { background: #161b22; border: 1px solid #30363d; border-radius: 6px;
           padding: 0.5rem 1rem; margin: 1rem 0; font-size: 0.9em; }
.profile pre { background: transparent; padding: 0; margin: 0.5rem 0; }
.disclaimer { background: #422006; border-left: 4px solid #d29922;
              padding: 1rem 1.25rem; color: #e3b341; border-radius: 4px; }
code, pre { font-family: ui-monospace, Menlo, monospace; }
pre { background: #161b22; padding: 1rem; border-radius: 6px; overflow-x: auto; }
"""


def render_html(markdown_body: str) -> str:
    body_html = md.markdown(markdown_body, extensions=["fenced_code", "tables"])
    return (
        "<!DOCTYPE html><html><head><meta charset='utf-8'>"
        "<title>Watchlist Digest</title>"
        f"<style>{_STYLE}</style></head><body>{body_html}</body></html>"
    )


def write_and_open(html: str, out_dir: Path = Path("digests")) -> Path:
    out_dir.mkdir(exist_ok=True)
    path = (out_dir / f"{date.today().isoformat()}.html").resolve()
    path.write_text(html)
    webbrowser.open(path.as_uri())
    return path
