"""End-to-end checks for the schedule page in a real browser (Playwright + Chromium).

    python -I dev/check_page.py            # runs everything, saves screenshots to dev/screens/

Expected results are computed here straight from events.json, independently of assets/app.js.
"""
import datetime as dt
import functools
import http.server
import io
import itertools
import json
import pathlib
import re
import sys
import threading
from zoneinfo import ZoneInfo

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
SHOTS = ROOT / "dev" / "screens"
SHOTS.mkdir(exist_ok=True)
DATA = json.loads((ROOT / "events.json").read_text(encoding="utf-8"))

failures: list[str] = []
passes = 0


def check(cond, label):
    global passes
    if cond:
        passes += 1
    else:
        failures.append(label)
        print("  FAIL:", label)


# ---------- independent expectations from events.json ----------
def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


day_order = {d: i for i, (d, _) in enumerate(sorted(DATA["dates"].items(), key=lambda kv: kv[1]))}
EVENTS = sorted(DATA["events"], key=lambda e: (day_order[e["day"]], e["start"], e["end"], e["title"]))
DAYS = [slug(d) for d in sorted(DATA["dates"], key=lambda d: DATA["dates"][d])]
TYPES = sorted({slug(e["type"]) for e in EVENTS})
VENUES = sorted({slug(e["venue"]) for e in EVENTS})


def expected(day=None, types=(), venues=()):
    return [slug(e["id"]) for e in EVENTS
            if (day is None or slug(e["day"]) == day)
            and (not types or slug(e["type"]) in types)
            and (not venues or slug(e["venue"]) in venues)]


def query(day=None, types=(), venues=()):
    parts = []
    if day:
        parts.append(f"day={day}")
    if types:
        parts.append("type=" + ",".join(types))
    if venues:
        parts.append("venue=" + ",".join(venues))
    return ("?" + "&".join(parts)) if parts else ""


# ---------- local server ----------
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(ROOT)))
threading.Thread(target=server.serve_forever, daemon=True).start()
BASE = f"http://127.0.0.1:{server.server_port}/"

# ---------- in-page helpers ----------
RENDERED_IDS = "() => [...document.querySelectorAll('#schedule-list li.event')].map(li => li.id)"
CONTRAST_JS = r"""
() => {
  const parse = c => { const m = c.match(/rgba?\(([^)]+)\)/); if (!m) return null; const p = m[1].split(/[ ,\/]+/).filter(Boolean).map(Number); return {r:p[0], g:p[1], b:p[2], a: p.length > 3 ? p[3] : 1}; };
  const lum = ({r,g,b}) => { const f = v => { v /= 255; return v <= .03928 ? v/12.92 : Math.pow((v+.055)/1.055, 2.4); }; return .2126*f(r) + .7152*f(g) + .0722*f(b); };
  const blend = (top, bottom) => ({ r: top.r*top.a + bottom.r*(1-top.a), g: top.g*top.a + bottom.g*(1-top.a), b: top.b*top.a + bottom.b*(1-top.a), a: 1 });
  const out = [];
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const seen = new Set();
  while (walker.nextNode()) {
    const node = walker.currentNode; const el = node.parentElement;
    if (!node.textContent.trim() || !el || seen.has(el)) continue; seen.add(el);
    if (el.closest('.hero, .site-footer, .sr-only, noscript, .toast, [hidden]')) continue;
    const r = el.getBoundingClientRect(); if (!r.width || !r.height) continue;
    const cs = getComputedStyle(el); if (cs.visibility === 'hidden') continue;
    // collect background layers from the element upwards
    let bg = {r:248, g:241, b:228, a:1}; const layers = [];
    for (let n = el; n; n = n.parentElement) { const c = parse(getComputedStyle(n).backgroundColor); if (c && c.a > 0) { layers.push(c); if (c.a >= 1) break; } }
    for (let i = layers.length - 1; i >= 0; i--) bg = layers[i].a >= 1 ? layers[i] : blend(layers[i], bg);
    let fg = parse(cs.color); if (fg.a < 1) fg = blend(fg, bg);
    const L1 = lum(fg), L2 = lum(bg); const ratio = (Math.max(L1,L2)+.05)/(Math.min(L1,L2)+.05);
    const size = parseFloat(cs.fontSize), bold = parseInt(cs.fontWeight) >= 700;
    const large = size >= 24 || (bold && size >= 18.66);
    out.push({ text: node.textContent.trim().slice(0, 40), cls: el.className, ratio: Math.round(ratio*100)/100, need: large ? 3 : 4.5 });
  }
  return out;
}
"""


def ratio(c1, c2):
    def lum(c):
        def f(v):
            v /= 255
            return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
        return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2])
    a, b = lum(c1), lum(c2)
    return (max(a, b) + 0.05) / (min(a, b) + 0.05)


def new_page(browser, width, height, **ctx):
    context = browser.new_context(viewport={"width": width, "height": height}, **ctx)
    page = context.new_page()
    errors = []
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda e: errors.append(str(e)))
    return context, page, errors


def ready(page):
    page.wait_for_selector("#schedule-list li.event, #schedule-list .notice", timeout=10000)


with sync_playwright() as p:
    browser = p.chromium.launch()

    # 1. Every single-value combination, loaded straight from the URL (also tests reading state on load)
    print("1. All day x type x venue combinations via URL")
    ctx, page, errors = new_page(browser, 1280, 900)
    combos = 0
    for day, t, v in itertools.product([None] + DAYS, [None] + TYPES, [None] + VENUES):
        types, venues = ((t,) if t else ()), ((v,) if v else ())
        page.goto(BASE + query(day, types, venues))
        ready(page)
        got = page.evaluate(RENDERED_IDS)
        want = expected(day, types, venues)
        check(got == want, f"combo day={day} type={t} venue={v}: got {got} want {want}")
        count = page.inner_text("#result-count")
        if want:
            want_text = f"All {len(EVENTS)} events" if not (day or t or v) else f"{len(want)} of {len(EVENTS)} events"
            check(count == want_text, f"count text {count!r} != {want_text!r}")
        else:
            check(page.locator(".notice").count() == 1, f"empty state missing for {day},{t},{v}")
        combos += 1
    # multi-select combinations
    for types in itertools.combinations(TYPES, 2):
        for venues in itertools.combinations(VENUES, 2):
            page.goto(BASE + query(None, types, venues))
            ready(page)
            check(page.evaluate(RENDERED_IDS) == expected(None, types, venues), f"multi {types} {venues}")
            combos += 1
    print(f"   {combos} combinations compared")
    check(not errors, f"console errors: {errors}")
    ctx.close()

    # 2. Phone journey: click filters, reload, keep state
    print("2. Phone journey: filter, reload, clear")
    ctx, page, errors = new_page(browser, 390, 844, device_scale_factor=2, is_mobile=True, has_touch=True)
    page.goto(BASE)
    ready(page)
    page.wait_for_timeout(500)
    page.screenshot(path=str(SHOTS / "phone-1-top.png"))
    check(page.evaluate(RENDERED_IDS) == expected(), "phone: initial list")
    page.click("label.seg:has(input[value=saturday])")
    page.click("label.chip:has(input[value=music])")
    page.click("label.chip:has(input[value=family])")
    want = expected("saturday", ("music", "family"))
    check(page.evaluate(RENDERED_IDS) == want, "phone: Saturday music+family after clicks")
    check("day=saturday" in page.url and "type=family,music" in page.url, f"phone: url has filters: {page.url}")
    page.reload()
    ready(page)
    check(page.evaluate(RENDERED_IDS) == want, "phone: list kept after reload")
    check(page.is_checked("input[value=saturday]") and page.is_checked("input[value=music]") and page.is_checked("input[value=family]"),
          "phone: controls still checked after reload")
    check(page.inner_text("#result-count") == f"{len(want)} of 14 events", "phone: count after reload")
    page.evaluate("window.scrollTo(0, 1100)")
    page.wait_for_timeout(400)
    page.screenshot(path=str(SHOTS / "phone-2-filtered-scrolled.png"))
    toolbar_top = page.evaluate("document.querySelector('.toolbar').getBoundingClientRect().top")
    check(abs(toolbar_top) < 1, f"phone: toolbar sticks to top when scrolled (top={toolbar_top})")
    # Filters jump button
    page.click(".toolbar [data-jump-filters]")
    page.wait_for_timeout(700)
    check(page.evaluate("document.activeElement && document.activeElement.value") == "saturday", "phone: Filters button focuses the filters")
    page.click(".toolbar [data-clear]")
    check(page.evaluate(RENDERED_IDS) == expected(), "phone: clear restores all")
    check(page.url.rstrip("/") == BASE.rstrip("/"), f"phone: url clean after clear: {page.url}")
    for w in (360, 390):
        page.set_viewport_size({"width": w, "height": 800})
        page.wait_for_timeout(150)
        sw = page.evaluate("[document.documentElement.scrollWidth, document.documentElement.clientWidth]")
        check(sw[0] <= sw[1], f"phone {w}px: no horizontal scroll {sw}")
    # tap target sizes
    small = page.evaluate("""() => [...document.querySelectorAll('.chip__face, .seg__face, .btn')]
        .filter(e => e.offsetParent).map(e => e.getBoundingClientRect()).filter(r => r.height < 40 || r.width < 40).length""")
    check(small == 0, f"phone: {small} controls smaller than 40px")
    # sessionStorage fallback: same tab, bare address keeps filters; new tab starts clean
    page.goto(BASE + "?venue=courtyard")
    ready(page)
    page.goto(BASE)
    ready(page)
    check(page.evaluate(RENDERED_IDS) == expected(None, (), ("courtyard",)), "same tab bare address restores filters")
    check(not errors, f"phone console errors: {errors}")
    ctx.close()
    ctx, page, errors = new_page(browser, 390, 844)
    page.goto(BASE)
    ready(page)
    check(page.evaluate(RENDERED_IDS) == expected(), "fresh tab starts with all events")
    ctx.close()

    # 3. Bad and extra URL parameters
    print("3. Unknown values are ignored, other parameters kept")
    ctx, page, errors = new_page(browser, 1280, 900)
    page.goto(BASE + "?utm_source=flyer&day=friday&type=dance,Music&venue=moon")
    ready(page)
    check(page.evaluate(RENDERED_IDS) == expected(None, ("music",)), "bad params: only Music applied")
    check(page.url.endswith("?utm_source=flyer&type=music"), f"bad params: url canonicalised: {page.url}")
    page.goto(BASE + "?venue=Library%20Hall")
    ready(page)
    check(page.evaluate(RENDERED_IDS) == expected(None, (), ("library-hall",)), "label-style venue in url accepted")
    ctx.close()

    # 4. Empty state and its one-click ways out
    print("4. Empty state")
    ctx, page, errors = new_page(browser, 390, 844, device_scale_factor=2)
    page.goto(BASE + "?day=saturday&type=talk&venue=bandstand")
    ready(page)
    check(page.locator(".notice").count() == 1, "empty: notice shown")
    page.locator(".notice").scroll_into_view_if_needed()
    page.screenshot(path=str(SHOTS / "phone-3-empty.png"))
    labels = page.locator(".notice [data-relax]").all_inner_texts()
    exp_relax = [f"Show both days ({len(expected(None, ('talk',), ('bandstand',)))})",
                 f"Any type of event ({len(expected('saturday', (), ('bandstand',)))})",
                 f"Any venue ({len(expected('saturday', ('talk',)))})"]
    exp_relax = [x for x in exp_relax if not x.endswith("(0)")]
    check(labels == exp_relax, f"empty: relax buttons {labels} != {exp_relax}")
    page.get_by_role("button", name=re.compile(r"^Any venue")).click()
    check(page.evaluate(RENDERED_IDS) == expected("saturday", ("talk",)), "empty: 'Any venue' relaxes venue only")
    ctx.close()

    # 5. Keyboard only
    print("5. Keyboard")
    ctx, page, errors = new_page(browser, 1280, 900)
    page.goto(BASE)
    ready(page)
    order = []
    for _ in range(30):
        page.keyboard.press("Tab")
        stop = page.evaluate("""() => { const a = document.activeElement;
            if (!a || a === document.body) return null;
            const s = getComputedStyle(a.matches('input') ? a.nextElementSibling : a);
            return [a.tagName + (a.value ? ':' + a.value : '') + (a.textContent.trim() ? ':' + a.textContent.trim().slice(0, 20) : ''), s.outlineStyle !== 'none' && parseFloat(s.outlineWidth) >= 2]; }""")
        if stop is None or (order and stop[0] == order[0][0]):
            break  # left the page or wrapped round to the start
        order.append(stop)
    names = [o[0] for o in order]
    print("   tab order:", names)
    check(names[0].startswith("A:") and "Skip" in names[0], "keyboard: skip link first")
    check(all(o[1] for o in order), f"keyboard: visible focus on every stop {order}")
    check(sum(1 for n in names if n.startswith("INPUT:") and n.split(":")[1] in ("all", *DAYS)) == 1, "keyboard: day radios are one tab stop")
    # operate: focus the day group, arrow to Saturday, tab to Music and press Space
    page.focus("input[name=day]:checked")
    page.keyboard.press("ArrowRight")
    check(page.is_checked("input[value=saturday]"), "keyboard: arrow key selects Saturday")
    page.focus("input[value=music]")
    page.keyboard.press("Space")
    check(page.evaluate(RENDERED_IDS) == expected("saturday", ("music",)), "keyboard: Space toggles Music")
    page.wait_for_timeout(900)
    page.screenshot(path=str(SHOTS / "desktop-keyboard-focus.png"))
    check(not errors, f"keyboard console errors: {errors}")
    ctx.close()

    # 6. During the festival: On now / Finished (London time, 16:30 on Saturday)
    print("6. During the festival")
    ctx, page, errors = new_page(browser, 1440, 900, timezone_id="Europe/London")
    page.clock.install(time=dt.datetime(2027, 5, 15, 16, 30, tzinfo=ZoneInfo("Europe/London")))
    page.goto(BASE + "?day=saturday")
    ready(page)
    now_ids = page.evaluate("() => [...document.querySelectorAll('li.is-now')].map(li => li.id)")
    past_ids = page.evaluate("() => [...document.querySelectorAll('li.is-past')].map(li => li.id)")
    sat = [e for e in EVENTS if e["day"] == "Saturday"]
    want_now = [slug(e["id"]) for e in sat if e["start"] <= "16:30" < e["end"]]
    want_past = [slug(e["id"]) for e in sat if e["end"] <= "16:30"]
    check(now_ids == want_now, f"on now {now_ids} != {want_now}")
    check(past_ids == want_past, f"finished {past_ids} != {want_past}")
    check(page.inner_text(f"#{want_now[0]} .status").strip().lower() == "on now", "on-now badge text")
    page.clock.run_for(2000)
    page.wait_for_timeout(900)  # let the entrance animation finish
    page.evaluate(f"document.getElementById('{want_now[0]}').scrollIntoView({{block: 'center'}})")
    page.wait_for_timeout(200)
    page.screenshot(path=str(SHOTS / "desktop-on-now.png"))
    ctx.close()

    # 7. Errors: server failure then retry; opened from a folder
    print("7. Error states")
    ctx, page, errors = new_page(browser, 390, 844, device_scale_factor=2)
    page.route("**/events.json", lambda r: r.fulfill(status=500, body="oops"))
    page.goto(BASE)
    ready(page)
    check("didn’t load" in page.inner_text(".notice"), "error: message shown")
    check(page.locator("#filters").is_hidden(), "error: filters hidden")
    check(page.locator("[data-jump-filters]").is_hidden(), "error: no dead-end Filters button")
    page.locator(".notice").scroll_into_view_if_needed()
    page.screenshot(path=str(SHOTS / "phone-4-error.png"))
    page.unroute("**/events.json")
    page.get_by_role("button", name="Try again", exact=True).click()
    page.wait_for_selector("#schedule-list li.event")
    check(page.evaluate(RENDERED_IDS) == expected(), "error: Try again recovers")
    ctx.close()
    ctx, page, errors = new_page(browser, 1280, 900)
    page.goto((ROOT / "index.html").as_uri())
    ready(page)
    check("python -m http.server" in page.inner_text(".notice"), "file://: organiser hint shown")
    ctx.close()

    # 8. Share: copies the current link (with filters) when there is no share sheet
    print("8. Share")
    ctx, page, errors = new_page(browser, 1280, 900)
    ctx.grant_permissions(["clipboard-read", "clipboard-write"], origin=BASE.rstrip("/"))
    page.add_init_script("delete Navigator.prototype.share; delete navigator.share;")
    page.goto(BASE + "?type=family")
    ready(page)
    page.click("[data-share]")
    page.wait_for_selector(".toast.is-visible")
    check("filters" in page.inner_text("#toast"), "share: toast mentions filters")
    check(page.evaluate("navigator.clipboard.readText()") == BASE + "?type=family", "share: clipboard has filtered link")
    ctx.close()

    # 9. Reduced motion
    print("9. Reduced motion")
    ctx, page, errors = new_page(browser, 1280, 900, reduced_motion="reduce")
    page.goto(BASE)
    ready(page)
    anim = page.evaluate("getComputedStyle(document.querySelector('.hero .sway')).animationName")
    check(anim == "none", f"reduced motion: lanterns still ({anim})")
    ctx.close()

    # 10. Contrast: paper side (computed in the browser) and hero (sampled from pixels)
    print("10. Contrast")
    ctx, page, errors = new_page(browser, 1280, 900, timezone_id="Europe/London")
    page.clock.install(time=dt.datetime(2027, 5, 15, 16, 30, tzinfo=ZoneInfo("Europe/London")))
    page.goto(BASE + "?type=music")
    ready(page)
    page.click("label.chip:has(input[value=family])")
    page.wait_for_timeout(600)
    rows = page.evaluate(CONTRAST_JS)
    page.goto(BASE + "?day=saturday&type=talk&venue=bandstand")  # empty state + dashed chips
    ready(page)
    rows += page.evaluate(CONTRAST_JS)
    bad = [r for r in rows if r["ratio"] < r["need"]]
    print(f"   {len(rows)} text elements checked; lowest:", sorted(rows, key=lambda r: r["ratio"])[:3])
    check(not bad, f"contrast failures: {bad}")
    # hero: screenshot with text hidden, sample the background under each text box
    page.goto(BASE)
    ready(page)
    boxes = page.evaluate("""() => ['.hero__title-main', '.hero__title-sub', '.hero__dates', '.hero__stats', '.btn--hero']
        .map(s => { const r = document.querySelector(s).getBoundingClientRect(); const c = getComputedStyle(document.querySelector(s)).color; return {s, x: r.x, y: r.y, w: r.width, h: r.height, c}; })""")
    page.add_style_tag(content=".hero__inner{visibility:hidden}")
    img = Image.open(io.BytesIO(page.screenshot(clip={"x": 0, "y": 0, "width": 1280, "height": 700}))).convert("RGB")
    for b in boxes:
        col = [int(float(x)) for x in re.findall(r"[\d.]+", b["c"])[:4]]
        alpha = float(re.findall(r"[\d.]+", b["c"])[3]) if b["c"].startswith("rgba") else 1
        worst = None
        for xx in range(int(b["x"]), int(b["x"] + b["w"]), 6):
            for yy in range(int(b["y"]), int(b["y"] + b["h"]), 4):
                bg = img.getpixel((min(xx, 1279), min(yy, 699)))
                fg = tuple(round(col[i] * alpha + bg[i] * (1 - alpha)) for i in range(3))
                r = ratio(fg, bg)
                worst = r if worst is None else min(worst, r)
        print(f"   hero {b['s']}: worst contrast {worst:.2f}")
        check(worst >= 4.5, f"hero contrast {b['s']} {worst:.2f}")
    ctx.close()

    # 11. Screenshots for review
    print("11. Screenshots")
    ctx, page, errors = new_page(browser, 1440, 900)
    page.goto(BASE)
    ready(page)
    page.wait_for_timeout(600)
    page.screenshot(path=str(SHOTS / "desktop-1-top.png"))
    page.goto(BASE + "?day=sunday&type=music,theatre")
    ready(page)
    page.wait_for_timeout(600)
    page.evaluate("window.scrollTo(0, 560)")
    page.wait_for_timeout(300)
    page.screenshot(path=str(SHOTS / "desktop-2-filtered.png"))
    page.goto(BASE)
    ready(page)
    page.emulate_media(media="print")
    page.screenshot(path=str(SHOTS / "print-view.png"), full_page=True)
    ctx.close()
    ctx, page, errors = new_page(browser, 390, 844, device_scale_factor=2, is_mobile=True, has_touch=True)
    page.goto(BASE)
    ready(page)
    page.wait_for_timeout(600)
    page.screenshot(path=str(SHOTS / "phone-full.png"), full_page=True)
    ctx.close()

    browser.close()

server.shutdown()
print(f"\n{passes} checks passed, {len(failures)} failed")
sys.exit(1 if failures else 0)
