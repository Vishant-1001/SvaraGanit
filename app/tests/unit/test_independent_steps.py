"""Step checking judged by a separate method: plain Fraction arithmetic on the generated text, with none of the app's own maths code."""
import json
import random
import shutil
import subprocess
from fractions import Fraction as F
from pathlib import Path

import pytest

from svaraganit.ast_engine import parse_equation_to_ast as P
from svaraganit.verification import verify_step

RUNNER = Path(__file__).parents[1] / "js" / "run_kernel.mjs"


def value(text: str, x: F) -> F:
    return eval(text.replace("/", "*O/"), {"__builtins__": {}, "O": F(1), "x": x})  # only text generated below


def root(left: str, right: str):
    """The single solution of a linear equation from two evaluations, or None."""
    at0, at1 = (value(left, F(x)) - value(right, F(x)) for x in (0, 1))
    return None if at1 == at0 else -at0 / (at1 - at0)


def side(r: random.Random) -> str:
    a, b, c = r.randint(-9, 9) or 1, r.randint(-9, 9), r.randint(2, 9)
    return r.choice([f"{a}*x+({b})", f"{a}*(x+({b}))", f"({a}*x+({b}))/{c}", f"x/{c}+({b})", f"{b}-{abs(a)}*x"])


def steps(seed: int, n: int):
    r = random.Random(seed)
    while n:
        a, b = side(r), side(r) if r.random() < 0.5 else str(r.randint(-20, 20))
        t = root(a, b)
        if t is None:
            continue
        m = r.randint(1, 9)
        c, d = r.choice([(f"({a})+{m}", f"({b})+{m}"), (f"({a})*{m}", f"({b})*{m}"), ("x", f"({t.numerator})/{t.denominator}"), ("x", f"({t.numerator + r.choice([1, -1])})/{t.denominator}"), (f"({a})-{m}", f"({b})+{m}"), (f"({a})*{m + 1}", b)])
        yield f"{a} = {b}", f"{c} = {d}", root(c, d) == t
        n -= 1


@pytest.mark.parametrize("seed", range(4))
def test_no_wrong_verdict_on_random_steps(seed):
    cases = list(steps(seed, 700))
    assert 200 < sum(ok for *_, ok in cases) < 500  # a real mix of right and wrong lines
    assert not [c for c in cases if verify_step(P(c[0], ["x"]), P(c[1], ["x"]), {}).valid != c[2]]
    if shutil.which("node"):
        jobs = [{"fn": "verify", "args": [a, b, ["x"], {}, []]} for a, b, _ in cases]
        out = json.loads(subprocess.run(["node", str(RUNNER)], input=json.dumps(jobs), capture_output=True, text=True, encoding="utf-8", timeout=60).stdout)
        assert [o["ok"][0] for o in out] == [ok for *_, ok in cases]
