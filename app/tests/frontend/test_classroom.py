"""The whole story in two real browsers: a teacher sends, a student solves by ear, the teacher comments, the student hears it."""
import re

from conftest import pw

expect = pw.expect
# Records every note: frequency, ear, start time. Nothing about the app is changed.
EARS = """() => { window.notes = []; const mk = AudioContext.prototype.createOscillator, pn = AudioContext.prototype.createStereoPanner; let last;
  AudioContext.prototype.createOscillator = function () { const o = mk.call(this), go = o.start.bind(o); last = { o }; const me = last; o.start = w => { me.at = w; me.hz = Math.round(o.frequency.value); window.notes.push(me); go(w); }; return o; };
  AudioContext.prototype.createStereoPanner = function () { const p = pn.call(this), me = last; Object.defineProperty(me, 'ear', { get: () => p.pan.value }); return p; }; }"""
HEARD = "() => window.notes.splice(0).map(n => [n.ear, n.hz])"


def send(teacher, question, kind="equation"):
    teacher.go("teach")
    teacher.page.locator(f"input[name=kind][value={kind}]").check()
    teacher.page.fill("#tq", question)
    teacher.page.locator("form button.primary").click()
    expect(teacher.page.get_by_role("heading", name="The question is ready.")).to_be_focused()
    return teacher.page.locator("#tlink").input_value()


def try_side(app, op, amount, where):
    app.page.locator(f"input[name=bop][value={op}_BOTH_SIDES]").check()
    app.page.fill("#operand", amount)
    app.page.locator(f"input[name=where][value={where}]").check()
    app.page.keyboard.press("Enter")


def test_teacher_student_and_back(make_app):
    teacher, student = make_app(), make_app()
    teacher.onboard()
    link = send(teacher, "Solve 2x + 3 = 11")
    code = link.rsplit("/", 1)[1]
    assert re.fullmatch(r"[A-HJ-NP-Z2-9]{8}", code)

    # The student follows the link on a new device: setting up must not lose it.
    p = student.page
    p.add_init_script(f"({EARS})()")
    p.goto(link)
    p.wait_for_selector("html[data-ready=yes]")
    p.fill("#pname", "Asha")
    p.locator("form button.primary").click()
    expect(p.get_by_role("heading", name="A question from your teacher")).to_be_focused()
    p.locator("button.primary").click()
    p.wait_for_selector(".tiles")

    # The balance: level, tipped when one side changes, level again when the other side does too.
    p.keyboard.press("Alt+9")
    expect(p.locator("#live")).to_contain_text("Level. Left side: 2 times x, plus 3. Right side: 11.")
    (l1, a), (r1, b), *_ = p.evaluate(HEARD)
    assert (l1, r1) == (-1, 1) and a == b
    try_side(student, "SUB", "3", "left")
    expect(p.locator("#live")).to_contain_text("Tipped. The right side is heavier.")
    (_, a), (_, b), *_ = p.evaluate(HEARD)
    assert a > b, "the heavier side must be the lower note"
    expect(p.get_by_role("button", name="Write this as my next line")).to_be_hidden()
    try_side(student, "SUB", "3", "right")
    expect(p.locator("#live")).to_contain_text("Level. Left side: 2 times x. Right side: 8. You can write this")
    p.get_by_role("button", name="Write this as my next line").click()
    p.keyboard.press("Enter")
    expect(p.locator(".ledger li")).to_have_count(2)

    # A typing slip is pointed out before sending, without saying which key.
    student.type_line("x = 5")
    p.get_by_role("button", name="Send to my teacher").click()
    warn = p.locator(".panel ul")
    expect(warn).to_contain_text("Line 2 does not follow, but it is one key away")
    assert "4" not in warn.inner_text()
    p.get_by_role("button", name="Go back to my work").click()
    p.get_by_role("button", name="Undo").click()
    student.type_line("x = 4")
    p.get_by_role("button", name="Send to my teacher").click()
    assert p.locator("#hname").input_value() == "Asha" and p.locator(".panel ul").count() == 0
    p.keyboard.press("Enter")
    expect(p.locator("#live")).to_contain_text("Sent to your teacher")

    # The teacher reads ordinary written maths, sees the undone line, and comments on line 1.
    t = teacher.page
    teacher.go(f"answers/{code}")
    work = t.locator("details.sheet")
    expect(work.locator("summary")).to_contain_text("Asha: Solved")
    assert work.locator("math").count() == 4 and work.locator("li.gone").count() == 1
    expect(work.locator("li.gone")).to_contain_text("Possible typing slip")
    work.get_by_role("button", name="Comment on line 1").click()
    t.keyboard.type("Good, you kept it level.")
    t.keyboard.press("Enter")
    expect(t.locator("#live")).to_contain_text("Saved")
    assert not teacher.axe()

    # The student hears it on that line, and keeps it offline.
    student.go("home")
    expect(p.locator("#live")).to_contain_text("Comments from your teacher: 1")
    p.locator("ul.list a").first.click()
    p.get_by_role("button", name="Go to line 1").click()
    line = p.locator("[data-line='1']")
    expect(line).to_be_focused()
    expect(line).to_contain_text("Teacher: Good, you kept it level.")
    assert not student.axe()


def test_chemical_equation_on_the_same_balance(make_app):
    teacher, student = make_app(), make_app()
    teacher.onboard()
    link = send(teacher, "2H2 + O2 -> 2H2O", "reaction")
    student.page.add_init_script(f"({EARS})()")
    student.onboard(name="Ravi")
    p = student.page
    student.go("class")
    code = link.rsplit("/", 1)[1]
    p.fill("#code", f"{code[:4]} {code[4:]}".lower())
    p.keyboard.press("Enter")
    p.locator("button.primary").click()
    p.wait_for_selector("#n0")
    assert [p.locator(f"#n{i}").input_value() for i in range(3)] == ["1", "1", "1"]
    p.fill("#n2", "2")
    p.keyboard.press("Enter")
    expect(p.locator("#live")).to_have_text("Not balanced yet. H: 2 left, 4 right.")
    n = p.evaluate(HEARD)
    assert len(n) == 8 and n[0][1] > n[1][1] and n[4][1] == n[5][1]  # hydrogen tips, oxygen is level
    p.fill("#n0", "2")
    p.keyboard.press("Enter")
    expect(p.locator("#live")).to_contain_text("Balanced. Every element matches.")
    p.fill("#n0", "0")
    p.keyboard.press("Enter")
    expect(p.locator("#n0")).to_be_focused()
    expect(p.locator("#live")).to_contain_text("from 1 to 99")
    p.get_by_role("button", name="Send to my teacher").click()
    p.keyboard.press("Enter")
    expect(p.locator("#live")).to_contain_text("Sent to your teacher")
    teacher.go(f"answers/{code}")
    expect(teacher.page.locator("summary")).to_contain_text("Ravi: Solved, 2 lines")
    teacher.page.get_by_role("button", name="Comment on all the work").click()
    teacher.page.keyboard.type("<b>Well done</b>")
    teacher.page.keyboard.press("Enter")
    expect(teacher.page.locator("#live")).to_contain_text("Saved")
    p.reload()
    p.wait_for_selector("html[data-ready=yes]")
    expect(p.locator("section.note")).to_contain_text("<b>Well done</b>")  # shown as text, never as HTML
    assert not student.axe() and not teacher.axe()


def test_sound_is_optional_and_the_words_stay(app):
    app.page.add_init_script(f"({EARS})()")
    app.onboard()
    app.start("skill_1_en", 1)
    app.page.keyboard.press("Alt+9")
    expect(app.page.locator("#live")).to_contain_text("Level")
    app.page.get_by_role("checkbox", name="Play sounds").uncheck()
    app.page.evaluate(HEARD)
    try_side(app, "ADD", "1", "left")
    expect(app.page.locator("#live")).to_contain_text("Tipped. The left side is heavier.")
    assert app.page.evaluate(HEARD) == []


def test_no_balance_where_it_would_give_the_check_away(app):
    app.onboard()
    app.start("skill_1_en", 2)
    assert app.page.get_by_role("button", name="Hear the balance").count() == 0
    app.page.keyboard.press("Alt+9")
    assert app.page.locator(".panel").count() == 0


def test_chemistry_works_offline_and_wrong_codes_are_explained(app):
    app.onboard()
    app.go("t/AAAAAAAA")
    expect(app.page.locator(".error")).to_contain_text("No question has this code")
    app.go("home")
    app.errors.clear()  # the browser logs the 404 itself
    app.page.wait_for_function("() => navigator.serviceWorker.controller || navigator.serviceWorker.ready.then(() => true)")
    app.page.reload()
    app.page.wait_for_function("() => !!navigator.serviceWorker.controller")
    app.page.context.set_offline(True)
    app.go("balance")
    app.page.fill("#chem", "h2 + O2 -> H2O")
    app.page.keyboard.press("Enter")
    expect(app.page.locator("#live")).to_contain_text("not a chemical formula")
    app.page.fill("#chem", "Mg + O2 -> MgO")
    app.page.keyboard.press("Enter")
    for i, n in enumerate("212"):
        app.page.fill(f"#n{i}", n)
    app.page.keyboard.press("Enter")
    expect(app.page.locator("#live")).to_contain_text("Balanced")
    app.go("home")
    expect(app.page.locator("h2", has_text="Finished")).to_be_visible()
    app.go("t/AAAAAAAA")
    expect(app.page.locator(".error")).to_contain_text("The server cannot be reached")
