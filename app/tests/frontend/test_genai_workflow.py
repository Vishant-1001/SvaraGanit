"""Workflow F in the browser. A local stand-in plays Gemini, so this proves our request, checks and labels, not Google's model."""
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest
from conftest import App, Server


@pytest.fixture
def gemini(tmp_path, monkeypatch):
    box = {"reply": {}, "status": 200, "seen": []}

    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            body = self.rfile.read(int(self.headers["Content-Length"]))
            box["seen"].append((self.path, self.headers.get("x-goog-api-key"), body))
            self.send_response(box["status"])
            self.end_headers()
            self.wfile.write(json.dumps({"candidates": [{"content": {"parts": [{"text": json.dumps(box["reply"])}]}}]}).encode())

        def log_message(self, *a):
            pass

    srv = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    monkeypatch.setenv("SVARA_GENAI_BASE_URL", f"http://127.0.0.1:{srv.server_port}")
    app = Server(tmp_path / "g.sqlite3")
    app.start(GEMINI_API_KEY="stand-in-key")
    box["url"] = app.url
    yield box
    app.stop()
    srv.shutdown()


def test_ai_draft_is_labelled_checked_and_optional(browser, gemini):
    c = browser.new_context()
    a = App(c.new_page(), gemini["url"])
    a.onboard()
    a.page.wait_for_selector("text=Server connected")

    def read(ai=True):
        a.go("home")
        a.go("import")
        a.page.fill("#iprose", "A number added to 5 makes 12")
        if ai:
            a.page.locator("#iai").check()
        a.page.locator("form button.primary").first.click()
        a.page.wait_for_selector("section.sheet h2")
        return a.page.locator("section.sheet").first.inner_text()

    assert "No equation was found" in read(ai=False) and not gemini["seen"]
    gemini["reply"] = {"equation": "n = 7", "unknown": "n", "givens": {}}  # solves it for the learner: refused
    t = read()
    assert "[OFFLINE-DETERMINISTIC]" in t and "AI help was not available" in t
    gemini["status"] = 500
    assert "[OFFLINE-DETERMINISTIC]" in read()
    gemini.update(status=200, reply={"equation": "n + 5 = 12", "unknown": "n", "givens": {}})
    t = read()
    assert "[LIVE-GENAI]" in t and "AI suggested the equation" in t and "uncertain" in t
    path, key, body = gemini["seen"][-1]
    assert key == "stand-in-key" and "stand-in-key" not in path and a.page.evaluate("async () => (await (await fetch('/api/v5/health')).text()).includes('stand-in')") is False
    a.page.get_by_role("button", name="Save and open").click()
    a.page.locator("ul.list button").nth(0).click()
    a.page.wait_for_selector(".tiles")
    a.type_line("n = 7")
    assert "Follows" in a.chips()[-1] and not a.errors
    c.close()
