"""Budgets from the specification, on this machine with a 4x CPU slowdown to stand in for a budget phone."""

from conftest import App


def test_workspace_is_ready_within_budget(app):
    app.onboard()
    app.page.context.new_cdp_session(app.page).send("Emulation.setCPUThrottlingRate", {"rate": 4})
    app.page.reload()
    app.page.wait_for_selector("html[data-ready=yes]")
    cold = app.page.evaluate("() => performance.now()")
    app.start("skill_4_en", 0)
    ms = app.page.evaluate("""async () => { const t = performance.now(); location.hash = '/home'; await new Promise(r => setTimeout(r, 0)); const wait = async s => { while (!document.querySelector(s)) await new Promise(r => setTimeout(r, 4)); };
      await wait('ul.list a[href^="#/work"]'); const u = performance.now(); document.querySelector('ul.list a[href^="#/work"]').click(); await wait('.tiles'); return [u - t, performance.now() - u]; }""")
    print(f"PERF cold start {cold:.0f} ms, open workspace {ms[1]:.0f} ms (4x CPU slowdown)")
    assert cold < 3000 and ms[1] < 1500


def test_transfer_size_is_small(server):
    import re
    import urllib.request

    get = lambda p: urllib.request.urlopen(server.url.replace("localhost", "127.0.0.1") + p).read()  # noqa: E731
    files = re.findall(r'"(/[^"]*)"', re.search(r"FILES = (\[.*?\])", get("/sw.js").decode()).group(1))
    total = sum(len(get(f)) for f in files)
    print(f"PERF whole app {total / 1024:.0f} KiB uncompressed in {len(files)} files")
    assert total < 700_000


def test_effort_of_the_main_task(browser, server):
    """Key presses and announcements to solve 5x - 2 = 3x + 8 by keyboard alone, from an open workspace."""
    c = browser.new_context()
    a = App(c.new_page(), server.url)
    a.onboard()
    a.start("skill_3_en", 1)
    a.page.evaluate("""() => { const live = document.getElementById('live'); window.n = { keys: 0, said: 0 }; addEventListener('keydown', e => { if (!['Alt', 'Shift', 'Control'].includes(e.key)) n.keys++; }, true);
        new MutationObserver(() => { if (live.textContent) n.said++; }).observe(live, { childList: true, characterData: true, subtree: true }); }""")
    for line in ("2x = 10", "x = 5"):
        a.page.keyboard.press("Alt+5")
        a.page.keyboard.press("Control+a")
        a.page.keyboard.type(line.replace(" ", ""))
        a.page.keyboard.press("Enter")  # the preview is read by moving focus to it, not by an announcement
        a.page.wait_for_selector(".panel button.primary:focus")
        a.page.keyboard.press("Enter")
        a.said()
    a.page.wait_for_function("() => document.querySelectorAll('.ledger li').length === 3")
    n = a.page.evaluate("() => window.n")
    print(f"PERF main task: {n['keys']} key presses, {n['said']} announcements, 2 lines written")
    assert "Solved" in a.said() and n["keys"] <= 20
    c.close()
