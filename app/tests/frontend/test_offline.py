"""The server is really stopped, not just the network flag set."""
import shutil
import time

import pytest
from conftest import ROOT, App, Server  # tests/frontend/conftest.py


@pytest.fixture
def own_server(tmp_path):
    s = Server(tmp_path / "o.sqlite3")
    s.start()
    yield s
    s.stop()


def test_full_journey_with_the_server_stopped(browser, own_server):
    c = browser.new_context(accept_downloads=True)
    a = App(c.new_page(), own_server.url)
    a.onboard("en")
    a.go("settings")
    a.page.locator("#sync").check()
    a.page.evaluate("async () => { await navigator.serviceWorker.ready; }")
    a.page.wait_for_timeout(500)
    own_server.stop()

    a.page.goto(own_server.url)  # a cold start with nothing listening
    a.page.wait_for_selector("html[data-ready=yes]")
    a.page.wait_for_selector("text=Working offline")
    a.go("library")
    assert a.page.locator("ul.list li").count() == 18
    a.start("skill_4_en", 0)
    a.type_line("3*x + 2*x = 10")  # a common slip: the right side was not multiplied
    assert "Does not follow" in a.chips()[-1]
    a.type_line("3*x + 2*x = 60")
    a.type_line("x = 12")
    assert "Solved" in a.said()
    a.page.reload()
    a.page.wait_for_selector(".tiles")
    assert a.page.locator(".ledger li").count() == 4
    work = a.page.url
    a.go("photo")
    assert "needs the internet" in a.page.locator(".note").inner_text()
    a.go("import")
    a.page.fill("#iprose", "Solve x + y = 3")
    a.page.locator("form button.primary").first.click()
    assert "more than one unknown" in a.page.locator("p.error:visible").inner_text()
    a.page.fill("#iprose", "If 5x + 1 = 16, find x.")
    a.page.locator("form button.primary").first.click()
    a.page.get_by_role("button", name="Save and open").click()
    a.page.locator("ul.list button").nth(0).click()
    a.page.wait_for_selector(".tiles")
    a.type_line("5*x = 15")
    a.start("skill_1_en", 2)
    a.type_line("y = 16")
    a.page.get_by_role("button", name="Finish").click()
    a.page.keyboard.press("Enter")
    with a.page.expect_download() as d:
        a.page.get_by_role("button", name="Page for a teacher").click()
    assert "<math" in open(d.value.path(), encoding="utf-8").read()

    own_server.start()  # back online: everything written offline is verified and stored
    a.page.evaluate("() => window.dispatchEvent(new Event('online'))")
    a.page.wait_for_selector("text=Server connected")
    a.go("home")
    for _ in range(30):
        a.go("settings")
        a.go("home")
        if a.page.locator("text=Saved on server").count() == 3:
            break
        time.sleep(0.2)
    assert a.page.locator("text=Saved on server").count() == 3, a.page.locator("main").inner_text()
    a.page.goto(work)
    assert not a.errors, a.errors
    c.close()


def test_update_is_offered_and_never_forced(browser, tmp_path):
    """Deploy a changed copy of the app on the same address while a learner is using the old one."""
    shutil.copytree(ROOT / "svaraganit", tmp_path / "svaraganit")
    srv = Server(tmp_path / "u.sqlite3", tmp_path)
    srv.start()
    c = browser.new_context()
    try:
        a = App(c.new_page(), srv.url)
        a.onboard()
        a.page.evaluate("async () => { await navigator.serviceWorker.ready; }")
        srv.stop()
        f = tmp_path / "svaraganit" / "static" / "locales" / "en.json"
        f.write_text(f.read_text(encoding="utf-8").replace("Choose a problem", "Pick a problem now"), encoding="utf-8")
        srv.start()
        a.page.reload()
        a.page.wait_for_selector("text=An update is ready")
        assert a.page.locator("text=Choose a problem").count() == 1  # still the old, complete version
        a.page.get_by_role("button", name="Update now").click()
        a.page.wait_for_selector("text=Pick a problem now")
        assert a.page.evaluate("async () => (await caches.keys()).length") == 1
    finally:
        c.close()
        srv.stop()


def test_api_replies_are_never_cached(browser, own_server):
    c = browser.new_context()
    a = App(c.new_page(), own_server.url)
    a.onboard()
    a.page.evaluate("async () => { await navigator.serviceWorker.ready; }")
    a.go("import")
    urls = a.page.evaluate("async () => { const o = []; for (const k of await caches.keys()) for (const r of await (await caches.open(k)).keys()) o.push(new URL(r.url).pathname); return o; }")
    assert "/static/js/kernel.js" in urls and not [u for u in urls if u.startswith("/api")]
    c.close()
