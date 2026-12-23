"""A real server and a real Chromium-family browser (Edge or Chrome if installed, else Playwright's own)."""

from __future__ import annotations

import os
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import pytest

pw = pytest.importorskip("playwright.sync_api", reason="playwright is needed for the browser tests")
ROOT = Path(__file__).parents[2]
AXE = (Path(__file__).parent / "vendor" / "axe.min.js").read_text(encoding="utf-8")


class Server:
    def __init__(self, db: Path, cwd: Path = ROOT) -> None:
        self.cwd = cwd
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            self.port = s.getsockname()[1]
        self.db, self.url, self.proc = db, f"http://localhost:{self.port}", None

    def start(self, **extra: str) -> None:
        env = {k: v for k, v in os.environ.items() if k != "GEMINI_API_KEY"} | {"SVARA_DB_PATH": str(self.db)} | extra
        self.proc = subprocess.Popen([sys.executable, "-m", "svaraganit", "--port", str(self.port)], cwd=self.cwd, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(150):
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{self.port}/healthz", timeout=1)
                return
            except OSError:
                time.sleep(0.1)
        raise RuntimeError("server did not start")

    def stop(self) -> None:
        if self.proc:
            self.proc.terminate()
            self.proc.wait(10)
            self.proc = None


@pytest.fixture(scope="session")
def server(tmp_path_factory):
    s = Server(tmp_path_factory.mktemp("srv") / "t.sqlite3")
    s.start()
    yield s
    s.stop()


@pytest.fixture(scope="session")
def browser():
    with pw.sync_playwright() as p:
        for ch in ("msedge", "chrome", None):
            try:
                b = p.chromium.launch(channel=ch) if ch else p.chromium.launch()
                break
            except pw.Error:
                continue
        else:
            pytest.skip("no Chromium-family browser found")
        yield b
        b.close()


class App:
    """Page object. Fails the test on any script error, console error or blocked resource."""

    def __init__(self, page, url: str) -> None:
        self.page, self.url, self.errors = page, url, []
        page.on("pageerror", lambda e: self.errors.append(f"pageerror {e}"))
        page.on("console", lambda m: self.errors.append(f"console {m.text}") if m.type == "error" and "ERR_CONNECTION" not in m.text and "ERR_INTERNET" not in m.text else None)

    def open(self) -> "App":
        self.page.goto(self.url)
        self.page.wait_for_selector("html[data-ready=yes]")
        return self

    def onboard(self, lang="en", guest=False, theme="light", audio="native", name="") -> "App":
        self.open()
        self.page.locator(f"input[name=lang][value={lang}]").check()
        self.page.wait_for_selector(f"html[lang={lang}]")
        self.page.wait_for_timeout(150)  # the form is redrawn in the new language
        self.page.locator(f"input[name=theme][value={theme}]").check()
        self.page.locator(f"input[name=audio][value={audio}]").check()
        if guest:
            self.page.locator("input[name=who][value=guest]").check()
        self.page.fill("#pname", name)
        self.page.locator("form button.primary").click()
        self.page.wait_for_selector("#nav:not([hidden])")
        return self

    def go(self, path: str) -> None:
        self.page.evaluate("p => { location.hash = '/' + p }", path)
        self.page.wait_for_timeout(250)

    def start(self, pack: str, which: int = 1) -> None:
        """which: 0 guided, 1 independent, 2 transfer, 3 assessment"""
        self.go(f"practice/{pack}")
        self.page.locator("ul.list button").nth(which).click()
        if which == 3:
            self.page.locator(".panel button.primary").click()
        self.page.wait_for_selector(".tiles")

    def type_line(self, text: str) -> None:
        n = self.page.locator(".ledger li").count()
        self.page.keyboard.press("Alt+5")
        self.page.fill("#line", text)
        self.page.keyboard.press("Enter")
        self.page.locator(".panel [aria-describedby=pv]").press("Enter")
        pw.expect(self.page.locator(".ledger li")).to_have_count(n + 1)

    def exprs(self) -> list:
        return self.page.evaluate("() => [...document.querySelectorAll('.ledger li:not(.gone) .sr[lang]')].map(x => x.textContent)")

    def chips(self) -> list:
        return self.page.locator(".ledger .chip").all_inner_texts()

    def said(self) -> str:
        self.page.wait_for_timeout(120)
        pw.expect(self.page.locator("#live")).not_to_be_empty()  # the app clears it, then writes 60 ms later
        return self.page.locator("#live").inner_text()

    def axe(self) -> list:
        self.page.evaluate(AXE)
        r = self.page.evaluate("() => axe.run(document, {runOnly: ['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa','best-practice']})")
        return [(v["id"], [n["html"][:160] for n in v["nodes"][:3]]) for v in r["violations"]]


@pytest.fixture
def make_app(server, browser):
    made = []

    def make(**kw) -> App:
        kw = {"viewport": {"width": 1280, "height": 900}, "accept_downloads": True} | kw
        c = browser.new_context(**kw)
        a = App(c.new_page(), server.url)
        made.append((c, a))
        return a

    yield make
    errs = [e for _, a in made for e in a.errors]
    for c, _ in made:
        c.close()
    assert not errs, errs


@pytest.fixture
def app(make_app):
    return make_app()
