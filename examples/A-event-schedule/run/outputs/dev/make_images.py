"""Render the link-preview card (assets/og-image.png, 1200x630) and the home-screen icon
(assets/apple-touch-icon.png, 180x180) from the page's own artwork.

Re-run after changing the dates or the hero artwork:   python -I dev/make_images.py
"""
import json
import pathlib
import re

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
index = (ROOT / "index.html").read_text(encoding="utf-8")
data = json.loads((ROOT / "events.json").read_text(encoding="utf-8"))

lanterns = re.search(r'<svg class="hero__lanterns".*?</svg>', index, re.S).group(0)
lane = re.search(r'<svg class="hero__lane".*?</svg>', index, re.S).group(0)

# Dates and types come from events.json so the card cannot drift from the schedule.
import datetime as dt
days = sorted(data["dates"].items(), key=lambda kv: kv[1])
d0, d1 = (dt.date.fromisoformat(v) for _, v in (days[0], days[-1]))
if (d0.year, d0.month) == (d1.year, d1.month):
    date_line = f"{days[0][0]} {d0.day} – {days[-1][0]} {d1.day} {d1:%B %Y}"
else:
    date_line = f"{days[0][0]} {d0.day} {d0:%B} – {days[-1][0]} {d1.day} {d1:%B %Y}"
types = sorted({e["type"] for e in data["events"]})
venues = {e["venue"] for e in data["events"]}
stats = f'{len(data["events"])} events · {len(venues)} venues · {" · ".join(types)}'

font_dir = (ROOT / "assets" / "fonts").as_uri()
card = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family: Fraunces; src: url('{font_dir}/fraunces-latin-wght-normal.woff2'); font-weight: 100 900; }}
@font-face {{ font-family: Fraunces; src: url('{font_dir}/fraunces-latin-wght-italic.woff2'); font-weight: 100 900; font-style: italic; }}
html, body {{ margin: 0; width: 1200px; height: 630px; overflow: hidden; }}
body {{ --paper: #f8f1e4; position: relative; color: #fff4dc; font-family: system-ui, 'Segoe UI', sans-serif; text-align: center;
  background: radial-gradient(90% 60% at 50% 105%, rgba(240,138,93,.6), transparent 70%),
              linear-gradient(180deg, #111228 0%, #1b1c40 38%, #2c2655 68%, #4f325f 100%); }}
.hero__lanterns {{ position: absolute; top: 0; left: 0; width: 1200px; height: 220px; overflow: visible; }}
.hero__string {{ fill: none; stroke: rgba(255,228,184,.42); stroke-width: 1.4; }}
.cord {{ fill: none; stroke: rgba(232,201,143,.6); stroke-width: 1.2; }}
.hero__lane {{ position: absolute; left: 0; bottom: 0; width: 1200px; height: 120px; }}
.hero__lane-buildings {{ fill: var(--paper); }}
.hero__windows {{ fill: #f4c062; }} .hero__windows .off {{ fill: #e6d6b8; }}
.text {{ position: absolute; left: 0; right: 0; top: 214px; }}
h1 {{ margin: 0; font-family: Fraunces, Georgia, serif; font-weight: 640; line-height: .95; letter-spacing: -.02em; text-shadow: 0 0 36px rgba(246,181,74,.4); }}
.main {{ display: block; font-size: 96px; }}
.sub {{ display: block; margin-top: 6px; font-size: 68px; font-style: italic; font-weight: 380; color: #ffd98f; }}
.dates {{ margin: 22px 0 0; font-size: 30px; font-weight: 700; letter-spacing: .02em; }}
.stats {{ margin: 10px 0 0; font-size: 22px; color: rgba(255,244,220,.85); }}
</style></head><body>
{lanterns}
<div class="text"><h1><span class="main">Lantern Lane</span><span class="sub">Arts Weekend</span></h1>
<p class="dates">{date_line}</p><p class="stats">{stats}</p></div>
{lane}
</body></html>"""

icon_svg = (ROOT / "assets" / "favicon.svg").read_text(encoding="utf-8").replace('rx="14"', 'rx="0"')
icon_page = f"""<!doctype html><html><head><style>html,body{{margin:0;width:180px;height:180px;background:#15162f}}
svg{{width:180px;height:180px;display:block}}</style></head><body>{icon_svg}</body></html>"""

dev = ROOT / "dev"
(dev / "_og-card.html").write_text(card, encoding="utf-8")
(dev / "_icon.html").write_text(icon_page, encoding="utf-8")

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1200, "height": 630})
    page.goto((dev / "_og-card.html").as_uri())
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(300)
    page.screenshot(path=str(ROOT / "assets" / "og-image.png"))
    page = browser.new_page(viewport={"width": 180, "height": 180})
    page.goto((dev / "_icon.html").as_uri())
    page.screenshot(path=str(ROOT / "assets" / "apple-touch-icon.png"))
    browser.close()

(dev / "_og-card.html").unlink()
(dev / "_icon.html").unlink()
print("date line:", date_line)
print("stats:", stats)
print("wrote assets/og-image.png and assets/apple-touch-icon.png")
