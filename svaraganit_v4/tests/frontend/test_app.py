"""Learner journeys in a real browser: onboarding, keyboard-only solving, speech, tables, figures, assessment, export, wipe."""
import json
import re

import pytest

STUB_SR = """
window.__spoken = []; window.__tones = []; window.__log = [];
const S = window.speechSynthesis; if (S) { S.speak = u => { window.__spoken.push(u.text); }; }
const mk = AudioContext.prototype.createOscillator;
AudioContext.prototype.createOscillator = function () { const o = mk.call(this); const st = o.start.bind(o); o.start = (...a) => { window.__tones.push(o.frequency.value); window.__log.push(['tone', performance.now()]); st(...a); }; return o; };
window.SpeechRecognition = window.webkitSpeechRecognition = class { start() { window.__log.push(['listen', performance.now()]); setTimeout(() => { if (window.__say) this.onresult({ results: [[{ transcript: window.__say }]] }); else this.onerror({ error: window.__srError || 'no-speech' }); this.onend(); }, 20); } abort() { this.onend(); } };
"""


def alt(a, n):
    a.page.keyboard.press(f"Alt+{n}")


def test_workflow_a_hindi_algebra_keyboard_only(app):
    app.onboard("hi")
    app.start("ncert_hi_algebra_09", 0)
    assert "समान" in app.page.locator(".tiles").get_attribute("aria-label")
    alt(app, 2)
    app.page.keyboard.press("ArrowDown")  # divide
    app.page.keyboard.press("Tab")
    app.page.keyboard.type("3")
    app.page.keyboard.press("Enter")
    assert "3 से भाग" in app.page.locator("#pv").inner_text()
    app.page.keyboard.press("Enter")
    alt(app, 1)
    app.page.keyboard.press("ArrowDown")
    app.page.keyboard.press("Tab")
    app.page.keyboard.type("2")
    app.page.keyboard.press("Enter")
    app.page.keyboard.press("Enter")
    assert app.chips() == ["दिया गया", "सही कदम", "सही कदम"]
    assert "5" in app.exprs()[-1] and "हल हो गया" in app.said()


def test_workflow_b_tamil_mistake_hint_undo_and_transfer(app):
    app.onboard("ta")
    app.start("tn_ta_algebra_09", 1)
    app.type_line("2*x = 22")
    assert "பொருந்தவில்லை" in app.chips()[-1]
    said = app.said()
    alt(app, 7)
    assert app.said() and not re.search(r"\d", app.page.locator(".note").last.inner_text())
    app.page.get_by_role("button", name="கடைசி வரியை நீக்கு").click()
    app.page.wait_for_selector(".ledger li.gone")
    app.type_line("2*x = 14")
    app.type_line("x = 7")
    app.page.get_by_role("button", name="மாற்றுப் பணி").click()
    app.page.wait_for_selector(".banner")
    app.type_line("y/2 = 8")
    app.type_line("y = 4")
    assert all("சரிபார்க்கவில்லை" in c for c in app.chips()[1:])  # nothing is revealed before finishing
    app.page.get_by_role("button", name="முடி", exact=True).click()
    app.page.keyboard.press("Enter")
    app.page.get_by_role("button", name="என் வரிகளை இப்போது சரிபார்").click()
    assert "✓" in "".join(app.page.locator(".chip.ok").evaluate_all("e => e.map(x => getComputedStyle(x, '::before').content)"))
    assert app.page.locator(".ledger .chip.bad").count() == 1 and said


def test_workflow_c_multi_header_table(app):
    app.onboard()
    app.start("ibps_en_di_table", 1)
    cell = app.page.locator(".data td button")
    cell.nth(0).focus()
    label = cell.nth(0).get_attribute("aria-label")
    assert all(x in label for x in ("Madurai", "FY 2024", "Women's groups", "120"))
    app.page.keyboard.press("Enter")
    app.page.keyboard.press("ArrowRight")
    app.page.keyboard.press("ArrowRight")
    app.page.keyboard.press("Enter")
    assert app.page.locator(".data td button[tabindex='0']").count() == 1
    app.page.select_option("#table-op", "percent_change")
    app.page.get_by_role("button", name="Write the setup").click()
    app.page.keyboard.press("Enter")
    assert app.page.input_value("#line") == "P = ((150 - 120)/120)*100"
    app.page.keyboard.press("Enter")
    app.page.keyboard.press("Enter")
    app.page.wait_for_selector(".ledger li:nth-child(2)")
    app.type_line("P = 20")
    assert "Does not follow" in app.chips()[-1]
    app.type_line("P = 25")
    assert "Follows" in app.chips()[-1]


def test_workflow_d_ambiguous_figure(app):
    app.onboard()
    app.start("tier2_ambiguous_scan_01", 0)
    assert "uncertain" in app.page.locator(".chip.warn").inner_text()
    alt(app, 5)
    app.page.fill("#line", "S = 4 + 12")
    app.page.keyboard.press("Enter")
    app.page.keyboard.press("Enter")
    assert "First choose" in app.said() and app.page.locator(".ledger li").count() == 1
    app.page.locator("input[name=reading]").nth(1).check()
    app.type_line("S = 4 + 12")
    assert "do not touch" in app.page.locator(".ledger li").last.inner_text()


def test_import_picture_to_solution(app, tmp_path):
    import io

    from PIL import Image

    from svaraganit import schematics as S
    from svaraganit.diagrams.svg_import import render_svg

    g, _ = render_svg(re.sub(r"<text.*?</text>", "", S.series_parallel()))
    b = io.BytesIO()
    Image.fromarray((g * 255).astype("uint8")).save(b, "PNG")
    (tmp_path / "c.png").write_bytes(b.getvalue())
    app.onboard()

    def read(prose, path=None):
        app.go("home")
        app.go("import")
        app.page.locator("input[name=kind][value=image]").check()
        app.page.fill("#iprose", prose)
        app.page.set_input_files("#ifile", path or tmp_path / "c.png")
        app.page.locator("form button.primary").first.click()
        app.page.wait_for_selector("section.sheet h2")
        return app.page.locator("section.sheet").first.inner_text()

    assert "uncertain" in read("V = 12 V. R_1 = 4, R_2 = 6 and R_3 = 12 in series")  # words and picture disagree
    Image.new("L", (300, 200), 255).save(tmp_path / "blank.png")
    t = read("V = 12 V", tmp_path / "blank.png")
    assert "would not guess" in t and "checked by the app" not in t
    t = read("V = 12 V. R_1 = 4 ohm in series with R_2 = 6 ohm and R_3 = 12 ohm in parallel")
    assert "checked by the app" in t and "[OFFLINE-DETERMINISTIC]" in t
    app.page.get_by_role("button", name="Save and open").click()
    app.page.locator("ul.list button").nth(0).click()
    app.page.wait_for_selector(".tiles")
    app.type_line("1/R_p = 1/6 + 1/12")
    app.type_line("R_p = 4")
    assert app.page.locator(".chip.ok").count() >= 3
    assert app.page.evaluate("async () => { const i = document.querySelector('img.figure'); await i.decode(); return i.naturalWidth > 100; }")


def test_import_table_builds_first_line(app):
    app.onboard()
    app.go("import")
    app.page.locator("input[name=kind][value=table]").check()
    app.page.fill("#ipaste", "District,FY24,FY25\nMadurai,120,150\nRanchi,160,200")
    app.page.locator("form button.primary").first.click()
    app.page.wait_for_selector(".data")
    app.page.locator(".data td button").nth(0).click()
    app.page.locator(".data td button").nth(1).click()
    app.page.select_option("#table-op", "ratio")
    app.page.get_by_role("button", name="Write the setup").click()
    app.page.get_by_role("button", name="Use this line").first.click()
    app.page.locator("ul.list button").nth(0).click()
    app.page.wait_for_selector(".tiles")
    app.type_line("P = 4/5")
    assert "Follows" in app.chips()[-1]


def test_workflow_e_assessment_lock(app):
    app.onboard()
    app.start("tn_ta_algebra_09", 3)
    p = app.page
    assert p.locator("#nav").is_hidden() and p.get_by_role("button", name="Hint").count() == 0 and p.get_by_role("button", name="Speak a step").count() == 0
    app.type_line("x = 99")
    assert "not checked" in app.chips()[-1]
    here = p.url
    p.evaluate("""() => { window.__pages = []; const v = document.getElementById('view');
      new MutationObserver(() => window.__pages.push(!!v.querySelector('.banner'))).observe(v, { childList: true }); }""")
    for path in ("library", "settings", "import", "practice/tn_ta_algebra_09"):
        app.go(path)
        p.wait_for_url(here)
    assert "Finish the assessment" in app.said()
    pages = p.evaluate("() => window.__pages")
    assert pages and all(pages), pages  # no other page was ever put on screen, not even briefly
    p.reload()
    p.wait_for_selector("html[data-ready=yes]")
    assert p.url == here and p.locator(".ledger li").count() == 2
    p.get_by_role("button", name="Finish").click()
    p.keyboard.press("Enter")
    p.wait_for_selector("text=This record is intact")
    assert p.locator(".chip.bad, .ledger .chip.ok").count() == 0 and p.get_by_role("button", name="Check my lines now").count() == 0


def test_tampered_local_record_is_reported(app):
    app.onboard()
    app.start("tn_ta_algebra_09", 1)
    app.type_line("2*x = 14")
    app.page.get_by_role("button", name="Finish").click()
    app.page.keyboard.press("Enter")
    app.page.wait_for_selector("text=This record is intact")
    app.page.evaluate("""() => new Promise(ok => { const r = indexedDB.open('svaraganit'); r.onsuccess = () => { const t = r.result.transaction('sessions', 'readwrite'), s = t.objectStore('sessions');
      s.getAll().onsuccess = e => { const x = e.target.result[0]; x.data.steps[1].raw_expression = '2*x = 15'; s.put(x); }; t.oncomplete = () => { r.result.close(); ok(); }; }; })""")
    app.page.reload()
    app.page.wait_for_selector("text=was changed after it was written")


def test_speech_order_readback_cancel_and_failures(make_app):
    a = make_app()
    a.page.add_init_script(STUB_SR)
    a.onboard()
    a.start("tn_ta_algebra_09", 1)
    a.page.evaluate("() => { window.__say = 'subtract four from both sides'; }")
    t0 = a.page.evaluate("() => performance.now()")
    alt(a, 6)
    a.page.wait_for_selector("#pv")
    assert "Heard: subtract four from both sides" in a.page.locator("#pv").inner_text()
    log = a.page.evaluate("() => window.__log")
    assert [x[0] for x in log] == ["tone", "listen"] and log[0][1] - t0 >= 190 and a.page.evaluate("() => window.__tones") == [880]
    a.page.keyboard.press("Escape")
    assert a.page.locator(".ledger li").count() == 1 and "Nothing was added" in a.said()
    alt(a, 6)
    a.page.wait_for_selector("#pv")
    a.page.keyboard.press("Enter")
    a.page.wait_for_selector(".ledger li:nth-child(2)")
    a.page.evaluate("() => { window.__say = 'banana equals two'; }")
    alt(a, 6)
    a.page.wait_for_timeout(700)
    assert "banana" in a.said() and a.page.locator(".ledger li").count() == 2
    a.page.evaluate("() => { window.__say = null; window.__srError = 'not-allowed'; }")
    alt(a, 6)
    a.page.wait_for_timeout(700)
    assert "microphone is blocked" in a.said()
    assert a.page.evaluate("() => window.__spoken") == []  # screen-reader mode never uses speech synthesis


def test_self_voicing_replaces_the_live_region(make_app):
    a = make_app()
    a.page.add_init_script(STUB_SR)
    a.onboard(audio="self")
    a.start("tn_ta_algebra_09", 1)
    a.type_line("2*x = 14")
    a.page.wait_for_timeout(150)
    assert a.page.evaluate("() => window.__spoken.some(x => x.includes('Line 1 follows'))")
    assert a.page.locator("#live").get_attribute("aria-live") == "off"


def test_only_one_maths_representation_is_exposed(app):
    app.onboard()
    app.start("ncert_hi_circuit_10", 0)
    counts = "() => ({ raw: [...document.querySelectorAll('main math')].filter(m => !m.closest('[aria-hidden=true]')).length, spoken: document.querySelectorAll('main .ledger .sr[lang], .tree').length })"
    assert app.page.evaluate(counts)["raw"] == 0
    b = app.page.locator("button[data-node]").first
    b.click()
    assert b.get_attribute("aria-expanded") == "true" and app.page.evaluate("() => document.activeElement.dataset.node")
    app.page.get_by_role("button", name="Inspect Raw MathML").click()
    c = app.page.evaluate(counts)
    assert c["raw"] == 2 and c["spoken"] == 0


def test_errors_keep_the_text_and_point_to_the_field(app):
    app.onboard()
    app.start("tn_ta_algebra_09", 1)
    alt(app, 5)
    app.page.fill("#line", "2*q = 14")
    app.page.keyboard.press("Enter")
    assert app.page.input_value("#line") == "2*q = 14" and app.page.locator("#line").get_attribute("aria-invalid") == "true"
    assert "not a symbol" in app.page.locator(".error").inner_text() and app.page.evaluate("() => document.activeElement.id") == "line"


def test_exports_are_real_files(app):
    app.onboard()
    app.start("ncert_hi_circuit_10", 1)
    app.type_line("1/R_p = 1/6 + 1/12")
    app.page.get_by_role("button", name="Finish").click()
    app.page.keyboard.press("Enter")
    app.page.wait_for_selector("text=This record is intact")
    got = {}
    for name in ("Page for a teacher", "Maths in Nemeth", "Problem text in Bharati", "Full record", "Problem file"):
        with app.page.expect_download() as d:
            app.page.get_by_role("button", name=name).click()
        got[d.value.suggested_filename] = open(d.value.path(), "rb").read()
    assert b"<math" in got["teacher.html"] and got["math.brf"].isascii() and got["text.brf"].isascii()
    rec = json.loads(got["record.json"])
    assert rec["chain_valid"] and rec["steps"][1]["is_mathematically_valid"]
    from svaraganit.exports import deserialize_pack_gzip

    assert deserialize_pack_gzip(got["problem.svara"]).pack_id == "ncert_hi_circuit_10"
    (app.page.context, app.go("import"))
    app.page.locator("input[name=kind][value=svara]").check()
    app.page.set_input_files("#ifile", {"name": "p.svara", "mimeType": "application/gzip", "buffer": got["problem.svara"]})
    app.page.locator("form button.primary").first.click()
    app.page.wait_for_selector("ul.list button")
    app.go("import")
    app.page.locator("input[name=kind][value=svara]").check()
    app.page.set_input_files("#ifile", {"name": "p.svara", "mimeType": "application/gzip", "buffer": b"garbage"})
    app.page.locator("form button.primary").first.click()
    assert "not a readable" in app.page.locator(".error").inner_text()


def test_guest_wipe_removes_device_and_server_data(app):
    app.onboard(guest=True, name="Asha")
    app.go("settings")
    app.page.locator("#sync").check()
    app.start("tn_ta_algebra_09", 1)
    app.type_line("2*x = 14")
    app.page.wait_for_selector("text=Saved on server")
    token = app.page.evaluate("() => new Promise(ok => { const r = indexedDB.open('svaraganit'); r.onsuccess = () => { r.result.transaction('profiles').objectStore('profiles').getAll().onsuccess = e => { r.result.close(); ok(e.target.result[0].token); }; }; })")
    listing = "async t => (await (await fetch('/api/v5/sessions', { headers: { 'X-Svara-Owner': t } })).json()).length"
    assert app.page.evaluate(listing, token) == 1
    app.go("settings")
    app.page.get_by_role("button", name="Erase this profile").click()
    app.page.get_by_role("button", name="Yes, erase everything").click()
    app.page.wait_for_selector("h1:has-text('Set up SvaraGanit')")
    app.page.wait_for_timeout(500)
    assert app.page.evaluate(listing, token) == 0
    left = app.page.evaluate("() => new Promise(ok => { const r = indexedDB.open('svaraganit'); r.onsuccess = () => { const t = r.result.transaction(['profiles', 'sessions', 'packs']), n = []; for (const s of ['profiles', 'sessions', 'packs']) t.objectStore(s).count().onsuccess = e => n.push(e.target.result); t.oncomplete = () => { r.result.close(); ok(n); }; }; })")
    assert left == [0, 0, 0]


def test_two_tabs_do_not_overwrite_each_other(app):
    app.onboard()
    app.start("tn_ta_algebra_09", 1)
    url = app.page.url
    other = app.page.context.new_page()
    other.goto(url)
    other.wait_for_selector(".tiles")
    app.type_line("2*x = 14")
    other.keyboard.press("Alt+5")
    other.fill("#line", "x + 2 = 9")
    other.keyboard.press("Enter")
    other.keyboard.press("Enter")
    other.wait_for_timeout(500)
    assert other.locator(".ledger li").count() == 2 and "14" in other.locator(".ledger li").nth(1).inner_text()
    assert "another tab" in other.locator("#live").inner_text()


def test_worked_example_and_language_switch(app):
    app.onboard()
    app.go("example/en_rational_algebra_10")
    n = app.page.locator(".ledger li").count()
    for _ in range(3):
        app.page.locator("button.primary:visible").click()
    assert app.page.locator(".ledger li").count() == n + 3 and "last line" in app.said()
    app.go("settings")
    app.page.locator("input[name=lang][value=ta]").check()
    app.page.wait_for_selector("h1:has-text('அமைப்புகள்')")
    assert app.page.locator("html").get_attribute("lang") == "ta"


@pytest.mark.parametrize("path", ["nonsense", "work/none", "review/none", "practice/none"])
def test_unknown_pages(app, path):
    app.onboard()
    app.go(path)
    assert "not found" in app.page.locator("h1").inner_text()
