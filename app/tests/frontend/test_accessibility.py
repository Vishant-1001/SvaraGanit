"""axe-core on every screen in three themes, reflow at 320 px, target size, focus and headings. Not a substitute for screen-reader testing."""
import pytest

SCREENS = ["home", "library", "practice/ncert_hi_circuit_10", "example/tn_ta_algebra_09", "import", "photo", "settings", "help"]
SMALL = """() => [...document.querySelectorAll('button, a, input:not([type=radio]):not([type=checkbox]), select, textarea, label.opt, summary')].filter(e => e.offsetParent && !e.closest('.skip') && e.id !== 'skip')
  .map(e => [e.getBoundingClientRect(), e.outerHTML.slice(0, 90)]).filter(([r]) => r.height < 43.5 || r.width < 43.5).map(x => x[1])"""
WIDE = "() => document.documentElement.scrollWidth - document.documentElement.clientWidth"


def sweep(a, check):
    a.open()
    check("start")
    a.onboard(a.lang, theme=a.theme)
    for s in SCREENS:
        a.go(s)
        check(s)
    a.start("ibps_en_di_table", 0)
    check("work table")
    a.start("ncert_hi_circuit_10", 0)
    a.type_line("R_p = 18")
    for n in (1, 5):
        a.page.keyboard.press(f"Alt+{n}")
        check(f"work panel {n}")
    a.page.fill("#line", "R_p = 18")
    a.page.keyboard.press("Enter")
    check("preview")
    a.page.keyboard.press("Escape")
    a.page.locator(".row button").last.click()
    a.page.locator(".panel button.primary").click()
    a.page.wait_for_selector(".sheet code")
    check("review")
    a.start("tn_ta_algebra_09", 3)
    check("assessment")


@pytest.mark.parametrize("theme,lang", [("light", "en"), ("yellow", "hi"), ("white", "ta")])
def test_axe_every_screen(app, theme, lang):
    app.theme, app.lang, found = theme, lang, {}
    app.page.emulate_media(reduced_motion="reduce")

    def check(name):
        app.page.wait_for_timeout(60)
        if v := app.axe():
            found[name] = v

    sweep(app, check)
    assert not found


@pytest.mark.parametrize("lang,size", [("en", "1"), ("ta", "1"), ("hi", "1.6")])
def test_reflow_and_targets_at_320px(make_app, lang, size):
    """320 CSS px is 1280 px at 400% zoom."""
    a = make_app(viewport={"width": 320, "height": 640})
    a.theme, a.lang, bad = "light", lang, {}

    def check(name):
        a.page.evaluate("s => document.documentElement.style.setProperty('--size', s)", size)
        if (w := a.page.evaluate(WIDE)) > 0:
            bad[name] = f"scrolls sideways by {w}px"
        if s := a.page.evaluate(SMALL):
            bad[name + " targets"] = s

    sweep(a, check)
    assert not bad


def test_focus_goes_to_the_heading_and_every_stop_is_visible(app):
    app.onboard()
    app.go("library")
    assert app.page.evaluate("() => document.activeElement.tagName") == "H1"
    app.start("tn_ta_algebra_09", 1)
    app.page.evaluate("() => { document.activeElement.blur(); }")
    seen = []
    for _ in range(40):
        app.page.keyboard.press("Tab")
        x = app.page.evaluate("() => { const e = document.activeElement; if (e === document.body) return null; const c = getComputedStyle(e), r = e.getBoundingClientRect(), l = document.getElementById('live').getBoundingClientRect(); return [e.outerHTML.slice(0, 60), c.outlineStyle !== 'none' && parseFloat(c.outlineWidth) >= 2, l.height === 0 || r.top < l.top]; }")
        if x is None:
            break
        seen.append(x)
    assert len(seen) >= 10 and all(x[1] and x[2] for x in seen), [x for x in seen if not (x[1] and x[2])]


def test_live_region_updates_are_polite_and_single(app):
    app.onboard()
    app.start("tn_ta_algebra_09", 1)
    assert app.page.locator("[aria-live]").count() == 1 and app.page.locator("[role=alert]").count() == 0
    app.page.evaluate("() => { window.__n = []; new MutationObserver(() => { const t = document.getElementById('live').textContent; if (t) window.__n.push(t); }).observe(document.getElementById('live'), { childList: true, characterData: true, subtree: true }); }")
    app.type_line("2*x = 14")
    app.page.wait_for_timeout(300)
    assert len(app.page.evaluate("() => window.__n")) == 1
