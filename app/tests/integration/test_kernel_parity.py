"""The offline JavaScript kernel and the Python engine must agree on every input."""

from __future__ import annotations

import json
import random
import shutil
import subprocess
from pathlib import Path

import pytest

from svaraganit import ast_engine as A
from svaraganit.curriculum_packs import build_bundled_curriculum_packs, public_pack
from svaraganit.extractors import extract_equations
from svaraganit.lexicon import estimate_syllables, number_to_words
from svaraganit.models import ASTIntent, LocaleCode, WorkspaceMode
from svaraganit.session import DerivationSession
from svaraganit.speech import OutOfSymbolTableError, normalize_vernacular_math_utterance
from svaraganit.verification import as_values, next_step_code, scope_issue, verify_step

pytestmark = pytest.mark.skipif(not shutil.which("node"), reason="node is needed to run the browser kernel outside a browser")
RUNNER = Path(__file__).parents[1] / "js" / "run_kernel.mjs"
S = ["x", "y", "R_p", "R_1", "R_2", "angle_A", "P", "B_24", "B_25"]
G = {"R_1": 4.0, "R_2": 6.0, "B_24": 120.0, "B_25": 150.0}


def js(jobs: list) -> list:
    r = subprocess.run(["node", str(RUNNER)], input=json.dumps([{"fn": f, "args": a} for f, a in jobs], ensure_ascii=False), capture_output=True, text=True, encoding="utf-8", timeout=120)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


def compare(jobs: list, py) -> None:
    bad = []
    for job, got in zip(jobs, js(jobs)):
        try:
            want = {"ok": json.loads(json.dumps(py(*job)))}
        except (A.UnsafeExpressionError, OutOfSymbolTableError) as exc:
            want = {"err": exc.code}
        if got != want:
            bad.append((job, "js", got, "py", want))
    assert not bad, f"{len(bad)} of {len(jobs)} differ, first: {bad[:4]}"


def rand_expr(r: random.Random, depth: int = 0, syms: tuple = ("x", "y", "R_1", "R_2", "R_p")) -> str:
    k = r.random()
    if depth > 3 or k < 0.35:
        return r.choice([str(r.randint(0, 12)), str(r.randint(1, 9)), r.choice(syms), r.choice(syms), "1.5", "0.25"])
    a, b = rand_expr(r, depth + 1, syms), rand_expr(r, depth + 1, syms)
    return r.choice([f"({a} + {b})", f"({a} - {b})", f"({a})*({b})", f"({a})/({b})", f"-({a})", f"({a})^{r.choice([2, 3, -1])}", f"{a} + {b}", f"{a} - {b}"])


def corpus(n: int, seed: int) -> list:
    r = random.Random(seed)
    return [f"{rand_expr(r)} = {rand_expr(r)}" for _ in range(n)]


BAD = ["", "x +", "(x", "x)", "2 3", "q = 1", "x = ", "= 3", "x^99", "x^y", "1/0 = x", "x; y", "x == 2", "9999999999999", "xy = 2", "2x = 4", "x×3÷2−1 = ४", "x² = 9", "((((((((((((((((((((((((((x))))))))))))))))))))))))))"]


def test_parser_tree_speech_mathml() -> None:
    ex = corpus(150, 1) + BAD
    fns = {"parse": lambda t, s: A.sanitize_math_expression(t, s), "tree": lambda t, s: A.parse_equation_to_ast(t, s).model_dump(), "mathml": lambda t, s: A.ast_to_mathml(A.parse_equation_to_ast(t, s)),
           "speak": lambda t, s, loc, f: A.verbalize_ast(A.parse_equation_to_ast(t, s), LocaleCode(loc), f)}
    jobs = [(f, [t, S]) for t in ex for f in ("parse", "tree", "mathml")] + [("speak", [t, S, loc, f]) for t in ex[:60] for loc in ("hi", "ta", "en") for f in (True, False)]
    compare(jobs, lambda f, a: fns[f](*a))


def test_unparse_round_trips_in_both() -> None:
    for t in corpus(300, 2):
        one = A.sanitize_math_expression(t, S)
        assert A.sanitize_math_expression(one, S) == one


def test_step_diff_and_syllables() -> None:
    c = corpus(80, 3)
    jobs = [("diff", [a, b, S, loc]) for a, b in zip(c, c[1:]) for loc in ("hi", "ta", "en")]
    pairs = [("2*x + 4 = 18", "2*x = 14"), ("1/R_p = 1/6 + 1/12", "1/R_p = 3/12"), ("x = 7", "x = 7"), ("(x+1)/(y+2) = 3", "(x+1)/(y+5) = 3"),
             ("P = ((B_25 - B_24)/B_24)*100", "P = ((65 - 50)/50)*100"), ("P = ((B_25 - B_24)/B_24)*100", "P = ((65 - 50)/B_24)*100"), ("P = ((B_25 - B_24)/B_24)*100", "P = ((65 - 50)/40)*100"),
             ("1/R_p = 1/R_1 + 1/R_2", "1/R_p = 1/4 + 1/12"), ("1/R_p = 1/4 + 1/12", "1/R_p = 3/12 + 1/12"), ("1/R_p = 1/4 + 1/4", "1/R_p = 3/12 + 1/4"), ("3*x + 6 = 21", "3*x + 6 - 6 = 21 - 6"), ("3*x + 6 = 21", "3*x + 6 - 6 = 21 + 6")]
    jobs += [("diff", [a, b, S, loc]) for a, b in pairs for loc in ("hi", "ta", "en")]
    compare(jobs, lambda f, a: list(A.compute_concise_step_diff(A.parse_equation_to_ast(a[0], S), A.parse_equation_to_ast(a[1], S), LocaleCode(a[3]))))
    texts = ["दायाँ पक्ष बदलकर बना: 3 बटा 12", "இடது பக்கம் 47", "The left side is now 128", "स्वरगणित", "R p", "Both sides times ninety", "squared is recorded to nineteen"]
    compare([("syl", [t, loc]) for t in texts for loc in ("hi", "ta", "en")], lambda f, a: estimate_syllables(*a))


def test_actions() -> None:
    lines = ["2*x + 4 = 18", "1/R_p = 1/R_1 + 1/R_2", "x/3 - 2 = 5", "0.5*x = 2", "x = 0", "3*(x + 2) = 21", "-x + y = 3", "x^2 = 9", "R_p = 12/3", "6/x + 1 = 4", "P = ((B_25 - B_24)/B_24)*100"]
    ints = [(a, o, t) for a in ("ADD_BOTH_SIDES", "SUB_BOTH_SIDES", "MUL_BOTH_SIDES", "DIV_BOTH_SIDES") for o in ("4", "x", "-3", "2*x", "1/2", "0", "x - x", "1.5", "x + 1", "", "x = 2", "zz") for t in (None,)]
    ints += [("INVERT_BOTH_SIDES", None, None), ("SUBSTITUTE_GIVEN", None, None), ("SUBSTITUTE_GIVEN", None, "R_1"), ("SUBSTITUTE_GIVEN", None, "x"), ("COMMIT_EXPRESSION", "x=2", None)]
    jobs = [("apply", [ln, {"action": a, "operand_expr": o, "target_symbol": t, "readback_text": ""}, S, G, simp]) for ln in lines for a, o, t in ints for simp in (True, False)]
    compare(jobs, lambda f, a: A.apply_ast_intent(a[0], ASTIntent(**a[1]), a[2], a[3], a[4]))


MISTAKES = [("2*x + 4 = 18", "2*x = 22"), ("2*x + 4 = 18", "x + 4 = 9"), ("3*(x + 2) = 21", "3*x + 2 = 21"), ("1/R_p = 1/6 + 1/12", "R_p = 18"), ("1/R_p = 1/4", "R_p = 1/4"), ("1/R_p = 1/6 + 1/12", "1/R_p = 2/18"),
            ("1/R_p = 1/R_1 + 1/R_2", "1/R_p = 1/6 + 1/6"), ("P = ((B_25 - B_24)/B_24)*100", "P = 20"), ("P = ((B_25 - B_24)/B_24)*100", "P = 25"), ("x^2 = 2*x", "x = 2"), ("x/(x-1) = 1/(x-1)", "x = 1"), ("6/x = 3", "x = 0"),
            ("5 - x = 2", "5 = 2 - x"), ("1/R_p = 1/R_1 + 1/R_2", "1/R_p = 5/12"), ("x = 1", "0 = 0"), ("x = 1", "1 = 2"), ("x*y = y", "x = 1"), ("(x+1)/(y+1) = 2", "x + 1 = 2*(y+1)"), ("(x^2-1)/(x-1) = 3", "x + 1 = 3"),
            ("R_p = R_1 + R_2", "R_p = 10"), ("R_p = R_1*R_2/(R_1+R_2)", "1/R_p = 1/R_1 + 1/R_2"), ("x = 2", "x"), ("x + y = 2", "x = 2 + y"), ("2*(x+1) + 3*x = 7", "2*x + 1 + 3*x = 7"), ("x = 2", "1/0 = x")]


def test_verification_and_next_step() -> None:
    r = random.Random(4)
    pairs = list(MISTAKES)
    lines = ["2*x + 4 = 18", "3*(x - 2) = 9", "6/x + 1 = 4", "x/3 - 2 = 5", "1/R_p = 1/6 + 1/12", "y/2 + x = 4"]
    for ln in lines:  # every action result is valid, and a nudged copy usually is not
        for a in ("ADD_BOTH_SIDES", "SUB_BOTH_SIDES", "MUL_BOTH_SIDES", "DIV_BOTH_SIDES"):
            o = str(r.randint(2, 9))
            out = A.apply_ast_intent(ln, ASTIntent(action=a, operand_expr=o, readback_text=""), S)
            pairs += [(ln, out), (ln, out + " + 1"), (out, ln)]
    small = [f"{rand_expr(r, 2, ('x', 'y'))} = {rand_expr(r, 2, ('x', 'y'))}" for _ in range(160)]
    pairs += list(zip(small, small[1:])) + [(t, t) for t in small[:40]]
    jobs = [("verify", [a, b, S, g, rel]) for a, b in pairs for g, rel in ((G, []), ({}, ["x + y = 5"]))]

    def py(f, a):
        v = verify_step(A.parse_equation_to_ast(a[0], S), A.parse_equation_to_ast(a[1], S), as_values(a[3]), [A.parse_equation_to_ast(x, S) for x in a[4]])
        return [v.valid, v.code]

    compare(jobs, py)
    compare([("next", [t, S, g]) for t in lines + small[:40] for g in ({}, G)], lambda f, a: next_step_code(A.parse_equation_to_ast(a[0], S), as_values(a[2])))


UTTER = ["एक बटा R_p बराबर एक बटा छह जमा एक बटा बारह", "ek bata R p barabar teen bata barah", "दोनों पक्षों से चार घटा दो", "dono side ko ulta karo", "मान रखो", "R 1 का मान रखो", "இரு பக்கமும் நான்கு கழி", "இரு பக்கத்தையும் இரண்டால் வகுக்கவும்",
         "divide both sides by two", "subtract two x from both sides", "add minus three to both sides", "x equals twenty-five point zero five", "x बराबर डेढ़ सौ", "x बराबर साढ़े तीन", "x சமம் ஆறில் ஒன்று", "x equals three quarters",
         "x equals two thousand three hundred and forty one", "angle A equals sixty five", "R one over six equals x", "3 times open bracket x plus 2 close bracket equals 21", "x बराबर दो तीन", "banana equals two", "दोनों पक्षों में जोड़ो", "", "both sides",
         "x squared equals 9", "2x + 4 = 18", "x बराबर पौने चार", "x बराबर सवा दो", "x equals minus seven", "z equals 2", "x equals point", "x बराबर ४७", "B twenty four equals 120", "€5", "x equals one and a half", "x equals two and three quarters", "x equals two hundred and one half", "x equals three and"]


def test_speech() -> None:
    def py(f, a):
        i = normalize_vernacular_math_utterance(*a)
        return [i.action, i.operand_expr, i.target_symbol, i.readback_text]

    jobs = [("utter", [u, S, loc]) for u in UTTER for loc in ("hi", "ta", "en")]
    for t in corpus(80, 5):  # speech output can be dictated back
        ast = A.parse_equation_to_ast(t, S)
        jobs += [("utter", [A.verbalize_ast(ast, LocaleCode(loc)), S, loc]) for loc in ("hi", "ta", "en")]
    compare(jobs, py)


def test_number_words_0_to_9999() -> None:
    out = js([("words", [loc]) for loc in ("hi", "ta", "en")] + [("unwords", [loc]) for loc in ("hi", "ta", "en")])
    for loc, words in zip(("hi", "ta", "en"), out[:3]):
        assert words["ok"] == [number_to_words(n, loc) for n in range(10000)]
    assert [o["ok"] for o in out[3:]] == [-1, -1, -1]


def test_sha() -> None:
    import hashlib

    texts = ["", "abc", "हिन्दी தமிழ் " * 30, "a" * 55, "a" * 56, "a" * 64, "स्वरगणित 10", "कई", "கணக்கு 12.5 4a R1", "Class 10: 3/4 (x)"]
    compare([("sha", [t]) for t in texts], lambda f, a: hashlib.sha256(a[0].encode()).hexdigest())


TEXTS = ["Solve: 2x + 6 = 18", "If 3x − 5 = 16, find x.", "Solve x + y = 10 and x - y = 4", "हल करें: 3x + 7 = 28", "(3x + 5)/2 = 10 को हल करें", "Find sin 30", "V = 12 V and 2*x = 4. Is it so?", "In a box, n/2 = 7", "x² = 9", "தீர்க்கவும்: 4y - 1 = 19", "", "a = b = c"]


def test_finding_equations_and_scope() -> None:
    compare([("find", [t]) for t in TEXTS], lambda f, a: extract_equations(a[0]))
    r, eqs = random.Random(5), ["2*x + 6 = 18", "x + y = 10", "x^2 = 9", "x = x", "1/x = 2", "x/(x - 1) = 1/(x - 1)", "(x + 2)^2 = x^2 + 16", "3 = 3", "V = I*R", "x^3 = x^3 + x - 2"]
    eqs += [f"{rand_expr(r, 2, ('x',))} = {rand_expr(r, 2, ('x',))}" for _ in range(150)]
    compare([("scope", [[e], g]) for e in eqs for g in ({}, {"I": 2.0, "R": 3.0})], lambda f, a: scope_issue([A.parse_equation_to_ast(e) for e in a[0]], as_values(a[1])))


def test_ledger_hashes_match() -> None:
    times = [f"2026-12-23T10:00:0{i}.000Z" for i in range(6)]
    for p in build_bundled_curriculum_packs():
        if p.scene and p.scene.verification_tier.value.startswith("TIER_2"):
            continue
        for mode in WorkspaceMode:
            ops = [("step", p.initial_expression), ("undo", None), ("step", p.initial_expression)]
            got = js([("session", [public_pack(p), "s-1", mode.value, times, ops])])[0]["ok"]
            s = DerivationSession(p, mode, session_id="s-1", started_at=times[0])
            s.commit_step(p.initial_expression, committed_at=times[1])
            s.withdraw_last(times[2])
            s.commit_step(p.initial_expression, committed_at=times[3])
            assert got == [[x.kind, x.raw_expression, x.sha256_chain_hash, x.is_mathematically_valid, x.committed_at] for x in s.steps]
            assert s.verify_exam_audit_chain()


def test_chemistry_agrees():
    from svaraganit.chemistry import ChemistryError, Reaction

    texts = ["H2 + O2 = H2O", "Fe + O2 -> Fe2O3", "Al(OH)3 + H2SO4 → Al2(SO4)3 + H2O", "KMnO4 + HCl -> KCl + MnCl2 + H2O + Cl2", "C₃H₈ + 5O₂ ⇌ 3CO₂ + 4H₂O", "CaCO3(s) -> CaO(s) + CO2(g)", "H2 + O2", "H2 + -> H2O",
             "Hx + O2 -> H2O", "h2 -> H2", "H2 -> O2", "Ca(OH -> CaO", "()2 -> H", "H0 -> H2", "H2O2 + H2 + O2 -> H2O", "Ca((OH)2)2 -> CaO", "", "2 -> 2", "H1000 -> H2", "NaCl -> Na + Cl2", "H + H -> H2"]
    r = random.Random(5)
    parts = ["H2", "O2", "H2O", "CO2", "C2H6", "Na", "NaOH", "Cl2", "HCl", "Mg(OH)2", "MgCl2", "N2", "NH3"]
    texts += [" + ".join(r.sample(parts, r.randint(1, 3))) + " -> " + " + ".join(r.sample(parts, r.randint(1, 3))) for _ in range(400)]

    def py(t):
        x = Reaction(t)
        return [x.text(), x.answer, x.elements, [[e, *v] for e, v in x.totals(x.answer).items()], x.state(x.answer), x.state([n if n * 2 > 99 else n * 2 for n in x.answer]), x.state([1] * len(x.species))]

    for t, got in zip(texts, js([("react", [t]) for t in texts])):
        try:
            want = {"ok": py(t)}
        except ChemistryError as e:
            want = {"err": e.code}
        assert got == want, t


def test_typing_slips_and_solutions():
    ok = lambda *a: js([("slip", [*a, ["x"]])])[0]["ok"]  # noqa: E731
    assert ok("2*x + 3 = 11", "2*x = 9") and ok("x = 12", "x = 21") and ok("x = 11", "x = 1") and ok("2*x + 3 = 11", "2*x - 3 = 11")
    assert not ok("2*x + 3 = 11", "2*x = 14") and not ok("2*x + 3 = 11", "x = 9")
    assert [x["ok"] for x in js([("solution", [t]) for t in ("2x + 3 = 11", "12/x = 3", "(x + 3)/4 = 5/2", "x = x", "x^2 = 4", "x + y = 2")])] == [["x", "4"], ["x", "4"], ["x", "7"], None, None, None]
