"""AI features in the browser. A local stand-in plays Gemini, so this proves our request, checks and labels, not Google's model."""
import base64
import io
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest
from conftest import App, Server
from PIL import Image, ImageFilter


@pytest.fixture
def gemini(tmp_path, monkeypatch):
    box = {"reply": {}, "status": 200, "seen": []}

    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            body = self.rfile.read(int(self.headers["Content-Length"]))
            box["seen"].append((self.path, self.headers.get("x-goog-api-key"), body))
            self.send_response(box["status"])
            self.end_headers()
            self.wfile.write(json.dumps({"candidates": [{"content": {"parts": [{"text": json.dumps(box["reply"](body.decode()) if callable(box["reply"]) else box["reply"])}]}}]}).encode())

        def log_message(self, *a):
            pass

    srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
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
    assert "AI help was not available" in t and "Save and open" in t
    gemini["status"] = 500
    assert "AI help was not available" in read()
    gemini.update(status=200, reply={"equation": "n + 5 = 12", "unknown": "n", "givens": {}})
    t = read()
    assert "AI suggested this equation" in t
    path, key, body = gemini["seen"][-1]
    assert key == "stand-in-key" and "stand-in-key" not in path and a.page.evaluate("async () => (await (await fetch('/api/v5/health')).text()).includes('stand-in')") is False
    a.page.get_by_role("button", name="Save and open").click()
    a.page.locator("ul.list button").nth(0).click()
    a.page.wait_for_selector(".tiles")
    a.type_line("n = 7")
    assert "Follows" in a.chips()[-1] and not a.errors
    c.close()


PAGE = """<meta charset=utf-8><body style="margin:0;background:#f4f1ea"><div style="padding:110px 90px;font:34px/1.7 'Nirmala UI',serif;color:#222">
<p>1. Solve for x: 2x + 6 = 18</p><p>2. हल करें: 3x + 7 = 28</p><p>3. A number added to 5 makes 12. Find the number.</p></div>"""


@pytest.fixture(scope="module")
def printed(browser):
    pg = browser.new_page(viewport={"width": 1000, "height": 700})
    pg.set_content(PAGE)
    im = Image.open(io.BytesIO(pg.screenshot())).convert("RGB")
    pg.close()
    return im


def jpeg(im):
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=88)
    return buf.getvalue()


def shadowed(im):
    ramp = Image.linear_gradient("L").rotate(90).resize(im.size).point(lambda v: 110 + v * 145 // 255)
    return Image.composite(im, Image.new("RGB", im.size, "black"), ramp)


VARIANTS = {
    "clear": (lambda im: im, "clear enough", ""),
    "shadow": (shadowed, "clear enough", ""),
    "slightly soft": (lambda im: im.resize((2400, 1680)).filter(ImageFilter.GaussianBlur(1.5)), "clear enough", ""),
    "dark": (lambda im: im.point(lambda v: v // 5), "too dark", ""),
    "badly blurred": (lambda im: im.filter(ImageFilter.GaussianBlur(12)), "blurred", ""),
    "blank in shadow": (lambda im: shadowed(Image.new("RGB", im.size, "#f4f1ea")), "Little or no print", ""),
    "blurred": (lambda im: im.filter(ImageFilter.GaussianBlur(7)), "blurred", ""),
    "cut off": (lambda im: im.crop((130, 0, 1000, 700)), "clear enough", "left"),
    "blank": (lambda im: Image.new("RGB", im.size, "#f4f1ea"), "Little or no print", ""),
}


def choose(a, data):
    a.page.set_input_files("#pfile", {"name": "p.jpg", "mimeType": "image/jpeg", "buffer": data})
    a.page.wait_for_selector("#pmsg")


@pytest.mark.parametrize("kind", VARIANTS)
def test_photo_is_judged_on_the_device_before_anything_is_sent(browser, gemini, printed, kind):
    change, want, side = VARIANTS[kind]
    c = browser.new_context()
    a = App(c.new_page(), gemini["url"])
    a.onboard()
    a.go("photo")
    choose(a, jpeg(change(printed)))
    said = a.page.locator("#pmsg").inner_text()
    assert want in said and (f"missing: {side}" in said if side else "missing" not in said), said
    assert not gemini["seen"] and not a.errors
    c.close()


@pytest.mark.parametrize("size", [26, 36])
@pytest.mark.parametrize("text", ["x + 1 = 2", "1. हल करें: 5x − 2 = 3x + 8"])
def test_a_sharp_page_with_very_little_print_is_not_called_blurred_or_empty(browser, gemini, text, size):
    c = browser.new_context(viewport={"width": 900, "height": 500})
    a, sheet = App(c.new_page(), gemini["url"]), c.new_page()
    sheet.set_content(f"<body style=\"padding:60px;font:{size}px 'Nirmala UI'\">{text}")
    a.onboard()
    a.go("photo")
    choose(a, sheet.screenshot())
    assert "clear enough" in a.page.locator("#pmsg").inner_text()
    choose(a, jpeg(Image.new("RGB", (900, 500), "white")))
    assert a.page.get_by_role("button", name="Read it anyway").count() == 1 or a.page.locator("#pmsg + button").count() == 1  # advice, never a dead end
    c.close()


def readings(one, two):
    make = lambda texts: {"questions": [{"number": str(i + 1), "text": t, "needs_figure": False} for i, t in enumerate(texts)]}
    return lambda body: make(two if "Proofread" in body else one) if "transcribe" in body else {"equation": "n + 5 = 12", "unknown": "n", "givens": {}}


def test_photo_to_solved_question_with_a_disagreement(browser, gemini, printed):
    gemini["reply"] = readings(["Solve for x: 2x + 6 = 18", "A number added to 5 makes 12. Find the number."], ["Solve for x: 2x + 8 = 18", "A number added to 5 makes 12. Find the number."])
    c = browser.new_context()
    a = App(c.new_page(), gemini["url"])
    a.onboard()
    a.go("photo")
    choose(a, jpeg(printed))
    a.page.get_by_role("button", name="Read the question").click()
    a.page.wait_for_selector("text=Questions found: 2")
    assert not a.axe()
    a.page.set_viewport_size({"width": 320, "height": 640})
    assert a.page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth") <= 0
    first = a.page.locator("section.sheet").nth(0)
    assert "Places to check: 1" in first.inner_text() and "Both readings agree" in a.page.locator("section.sheet").nth(1).inner_text()
    first.get_by_role("button", name="This is right").click()  # refused until the learner has chosen
    assert first.locator(".error").is_visible() and a.page.evaluate("document.activeElement.className") == "error"
    group = first.get_by_role("group")
    assert "2x +" in group.locator("legend").inner_text()
    assert "2 of 3 readings" in group.inner_text() and group.locator("input:checked").count() == 0  # evidence, not a decision
    group.get_by_label("6. 2 of 3 readings").check()
    first.get_by_role("button", name="This is right").click()
    a.page.get_by_role("button", name="Save and open").click()
    a.page.locator("ul.list button").nth(0).click()
    a.page.wait_for_selector(".tiles")
    a.type_line("2x = 12")
    a.type_line("x = 6")
    assert all("Follows" in x for x in a.chips()[-2:]) and not a.errors
    sent = [json.loads(b) for _, _, b in gemini["seen"] if b"transcribe" in b]
    assert len(sent) == 3 and len({str(x) for x in sent}) == 3  # two readings, then a third because they differed
    c.close()


def test_a_photo_without_print_or_ai_ends_somewhere_useful(browser, gemini, printed):
    c = browser.new_context()
    a = App(c.new_page(), gemini["url"])
    a.onboard()
    a.go("photo")
    gemini["reply"] = {"questions": []}
    choose(a, jpeg(printed))
    a.page.get_by_role("button", name="Read the question").click()
    a.page.wait_for_selector("text=No maths question was found")
    gemini["status"] = 500
    a.page.get_by_role("button", name="Read the question").click()
    a.page.wait_for_selector("text=could not be read just now")
    c.close()
