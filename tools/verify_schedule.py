"""Independent browser check for example A (written by the reviewer, not the session under test).

It uses Playwright's Chromium and does not reuse the session's own dev/check_page.py.
The expected results come from events.json, computed here.

Usage: python tools/verify_schedule.py <site dir containing index.html + events.json> <screenshot out dir>
"""
import functools
import http.server
import json
import re
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

site, shots = Path(sys.argv[1]), Path(sys.argv[2])
shots.mkdir(parents=True, exist_ok=True)
events = json.loads((site / "events.json").read_text(encoding="utf-8"))["events"]

handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(site))
handler.log_message = lambda *a, **k: None
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f"http://127.0.0.1:{srv.server_port}/"

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print(("PASS" if ok else "FAIL"), name, detail)


def visible_titles(page):
    return sorted(page.eval_on_selector_all(
        "article", "els => els.filter(e => e.offsetParent !== null)"
                   ".map(e => (e.querySelector('h2,h3,h4')||{}).textContent?.trim())"))


def expected(day=None, types=(), venues=()):
    return sorted(e["title"] for e in events
                  if (not day or e["day"] == day) and (not types or e["type"] in types)
                  and (not venues or e["venue"] in venues))


def pick(page, role, label, on=True):
    """Click the visible label of a (visually hidden) native input, as a visitor would."""
    inp = page.get_by_role(role, name=re.compile(rf"^{label}\b", re.I)).first
    if inp.is_checked() != on:
        inp.evaluate("e => (e.labels && e.labels[0] ? e.labels[0] : e).scrollIntoView({block:'center'})")
        box = inp.evaluate("e => { const r = (e.labels && e.labels[0] ? e.labels[0] : e).getBoundingClientRect();"
                           " return [r.x + r.width/2, r.y + r.height/2]; }")
        page.mouse.click(*box)
    page.wait_for_timeout(300)
    assert inp.is_checked() == on, f"{label} did not toggle"


with sync_playwright() as p:
    browser = p.chromium.launch()
    for vp_name, vp in (("desktop", {"width": 1280, "height": 900}), ("narrow375", {"width": 375, "height": 812})):
        ctx = browser.new_context(viewport=vp)
        page = ctx.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: m.type == "error" and errors.append(m.text))
        page.goto(BASE)
        page.wait_for_selector("article")
        page.wait_for_timeout(400)

        # A7 data fidelity: every event card shows its own title, start time, venue and type
        # a card's time column sits beside the <article> and its day is the enclosing section heading,
        # so read the whole event row plus the day heading
        cards = page.eval_on_selector_all("article", """els => els.map(e => {
            const row = e.parentElement, sec = e.closest('section');
            const day = sec ? (sec.querySelector('h2,h3')||{}).textContent || '' : '';
            return day + ' || ' + row.innerText; })""")
        bad = []
        for e in events:
            card = next((c for c in cards if e["title"] in c), None)
            if not card or not all(s.lower() in card.lower() for s in (e["day"], e["start"], e["end"], e["venue"], e["type"])):
                bad.append(e["id"])
        check(f"[{vp_name}] A7 all 14 events render with correct time/venue/type", len(cards) == 14 and not bad,
              f"cards={len(cards)} mismatched={bad}")
        page.screenshot(path=str(shots / f"{vp_name}-1-all.png"), full_page=False)

        # A1 filter correctness via accessible controls
        pick(page, "radio", "Saturday")
        pick(page, "checkbox", "Music")
        got = visible_titles(page)
        check(f"[{vp_name}] A1 Saturday+Music", got == expected("Saturday", ["Music"]), str(got))
        page.screenshot(path=str(shots / f"{vp_name}-2-saturday-music.png"), full_page=False)

        # A2 persistence across reload
        page.reload()
        page.wait_for_selector("article")
        page.wait_for_timeout(400)
        got2 = visible_titles(page)
        sat = page.get_by_role("radio", name=re.compile(r"^Saturday", re.I)).first.is_checked()
        mus = page.get_by_role("checkbox", name=re.compile(r"^Music", re.I)).first.is_checked()
        check(f"[{vp_name}] A2 reload keeps controls and results", sat and mus and got2 == got, f"sat={sat} music={mus}")

        # A3 empty state
        pick(page, "checkbox", "Workshop")
        pick(page, "checkbox", "Music", on=False)
        pick(page, "checkbox", "Bandstand")
        txt = page.inner_text("main") if page.locator("main").count() else page.inner_text("body")
        has_clear = page.get_by_role("button", name=re.compile("clear", re.I)).count() > 0
        check(f"[{vp_name}] A3 empty state message + way out", visible_titles(page) == [] and has_clear
              and re.search(r"nothing|no events|0 of", txt, re.I), "")
        page.get_by_text(re.compile("Nothing matches|No events", re.I)).first.scroll_into_view_if_needed()
        page.screenshot(path=str(shots / f"{vp_name}-3-empty.png"), full_page=False)

        # Sunday + Workshop (second A1 case), starting from cleared state
        page.goto(BASE + "?")
        page.get_by_role("button", name=re.compile("clear all", re.I)).first.click() if \
            page.get_by_role("button", name=re.compile("clear all", re.I)).count() else None
        page.wait_for_timeout(250)
        pick(page, "radio", "Sunday")
        pick(page, "checkbox", "Workshop")
        got = visible_titles(page)
        check(f"[{vp_name}] A1 Sunday+Workshop", got == expected("Sunday", ["Workshop"]), str(got))

        # A5 narrow viewport: no horizontal page scroll
        sw = page.evaluate("[document.documentElement.scrollWidth, innerWidth]")
        check(f"[{vp_name}] A5 no horizontal page scroll", sw[0] <= sw[1], f"scrollWidth={sw[0]} innerWidth={sw[1]}")
        if vp_name == "narrow375":
            page.screenshot(path=str(shots / f"{vp_name}-4-fullpage.png"), full_page=True)

        # A6 console
        check(f"[{vp_name}] A6 no console errors / page errors", not errors, "; ".join(errors)[:300])
        ctx.close()
    browser.close()

srv.shutdown()
failed = [r for r in results if not r[1]]
print(f"\n{len(results) - len(failed)}/{len(results)} checks passed")
sys.exit(1 if failed else 0)
