"""Budgets from the specification, on this machine with a 4x CPU slowdown to stand in for a budget phone."""


def test_workspace_is_ready_within_budget(app):
    app.onboard()
    app.page.context.new_cdp_session(app.page).send("Emulation.setCPUThrottlingRate", {"rate": 4})
    app.page.reload()
    app.page.wait_for_selector("html[data-ready=yes]")
    cold = app.page.evaluate("() => performance.now()")
    app.start("ncert_hi_circuit_10", 0)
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
