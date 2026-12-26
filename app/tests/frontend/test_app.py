"""Learner journeys in a real browser: onboarding, keyboard-only solving, typing a question, speech, handing work in, erasing."""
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
    app.page.get_by_role("button", name="புதிய கணக்கு").click()
    app.page.wait_for_selector(".banner")
    app.type_line("y/2 = 8")
    app.type_line("y = 4")
    assert all("சரிபார்க்கவில்லை" in c for c in app.chips()[1:])  # nothing is revealed before finishing
    app.page.get_by_role("button", name="முடி", exact=True).click()
    app.page.keyboard.press("Enter")
    app.page.get_by_role("button", name="என் வரிகளை இப்போது சரிபார்").click()
    assert "✓" in "".join(app.page.locator(".chip.ok").evaluate_all("e => e.map(x => getComputedStyle(x, '::before').content)"))
    assert app.page.locator(".ledger .chip.bad").count() == 1 and said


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
    app.start("skill_4_en", 0)
    counts = "() => ({ raw: [...document.querySelectorAll('main math')].filter(m => !m.closest('[aria-hidden=true]')).length, spoken: document.querySelectorAll('main .ledger .sr[lang], .tree').length })"
    assert app.page.evaluate(counts)["raw"] == 0
    b = app.page.locator("button[data-node]").first
    b.click()
    assert b.get_attribute("aria-expanded") == "true" and app.page.evaluate("() => document.activeElement.dataset.node")
    app.page.get_by_role("button", name="Let my screen reader read the maths itself").click()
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


def ask(app, text):
    app.go("home")
    app.go("import")
    app.page.fill("#iprose", text)
    app.page.locator("form button.primary").first.click()
    app.page.wait_for_selector("section.sheet h2, p.error")
    return app.page.locator("main").inner_text()


def test_typed_question_to_a_page_for_the_teacher(app):
    app.onboard()
    ask(app, "If 3x − 5 = 16, find x.")
    app.page.get_by_role("button", name="Save and open").click()
    app.page.locator("ul.list button").nth(1).click()
    app.page.wait_for_selector(".tiles")
    app.type_line("3x = 11")
    app.type_line("3x = 21")
    app.type_line("x = 7")
    assert "Solved" in app.said()
    app.page.get_by_role("button", name="Finish").click()
    app.page.keyboard.press("Enter")
    with app.page.expect_download() as d:
        app.page.get_by_role("button", name="Page for a teacher").click()
    html = open(d.value.path(), encoding="utf-8").read()
    assert html.count("<math") == 4 and "find x" in html and "Does not follow" in html and "undefined" not in html


@pytest.mark.parametrize("text,why", [("Solve x + y = 10 and x - y = 4", "more than one unknown"), ("Find the roots of x^2 - 5x + 6 = 0.", "more than one answer"), ("Show that 2x + 1 = 2x + 3", "one single answer"), ("Find sin 30", "No equation was found")])
def test_questions_it_cannot_finish_are_refused_at_the_start(app, text, why):
    app.onboard()
    assert why in ask(app, text)
    assert app.page.get_by_role("button", name="Save and open").count() == (1 if "No equation" in why else 0)
    if "No equation" in why:  # the learner's own first line meets the same rule
        app.page.fill("#wfirst", "x^2 = 9")
        app.page.keyboard.press("Enter")
        assert "more than one answer" in app.page.locator("p.error:visible").inner_text()
    app.errors = [e for e in app.errors if "status of 400" not in e]  # the refusal itself


def test_the_current_line_comes_before_the_actions_and_can_be_heard_from_anywhere(app):
    app.onboard()
    app.start("skill_3_en", 1)
    order = app.page.evaluate("""() => { const y = s => [...document.querySelectorAll('main *')].indexOf(document.querySelector(s)); return [y('#prob-h'), y('.w-now .m, .w-now math'), y('.tiles'), y('.ledger')]; }""")
    assert order == sorted(order) and order[0] >= 0
    app.type_line("5*x = 3*x + 10")
    alt(app, 1)
    app.page.keyboard.press("Tab")
    app.page.keyboard.type("3x")
    alt(app, 8)
    assert app.said().startswith("Line 1:") and "equals" in app.said()
    assert app.page.input_value("#operand") == "3x" and app.page.evaluate("() => document.activeElement.id") == "operand"  # nothing typed is lost


def test_work_saved_by_the_wider_version_can_still_be_read_and_saved(app):
    from svaraganit.curriculum_packs import build_bundled_curriculum_packs, public_pack
    pack = next(public_pack(p) for p in build_bundled_curriculum_packs() if p.pack_id == "ncert_hi_circuit_10")
    app.onboard()
    app.start("skill_1_en", 1)
    app.type_line("2x = 12")
    app.page.evaluate("""async pack => { const name = (await indexedDB.databases())[0].name, o = await new Promise(r => { const q = indexedDB.open(name); q.onsuccess = () => r(q.result); });
        const store = [...o.objectStoreNames].find(n => /session/i.test(n)), tx = o.transaction(store, 'readwrite'), s = tx.objectStore(store);
        const row = await new Promise(r => { const q = s.getAll(); q.onsuccess = () => r(q.result[0]); });
        for (const mode of ['guided_practice', 'exam_slate']) { const x = structuredClone(row); x.key = `${x.profile}/old-${mode}`; Object.assign(x.data, { session_id: `old-${mode}`, mode, pack }); x.data.steps[0].raw_expression = pack.initial_expression; x.data.steps[1].raw_expression = 'R_p = 4'; s.put(x); }
        await new Promise(r => { tx.oncomplete = r; }); o.close(); }""", pack)
    app.go("home")
    assert app.page.locator("h2", has_text="From an earlier version").count() == 1 and app.page.get_by_role("link", name="Continue").count() == 1
    for mode in ("guided_practice", "exam_slate"):
        app.go(f"work/old-{mode}")
        app.page.wait_for_selector("section.noprint")
        assert app.page.locator(".ledger li").count() == 2 and app.page.locator(".tiles").count() == 0
        with app.page.expect_download() as d:
            app.page.get_by_role("button", name="Page for a teacher").click()
        assert "<math" in open(d.value.path(), encoding="utf-8").read()


def test_nothing_from_the_removed_features_is_left_on_screen(app):
    app.onboard()
    seen = ""
    for path in ("home", "library", "import", "photo", "settings", "help", "practice/skill_1_en"):
        app.go(path)
        seen += app.page.locator("body").inner_text()
    for word in ("Assessment", "Braille", "circuit", "table", "triangle", ".svara"):
        assert word.lower() not in seen.lower(), word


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
