"""Given-aware SymPy step verification and deterministic misconception diagnosis.

A step is accepted when it has exactly the solutions of the reference line (after substituting known values),
or when it restates one of the problem's own relations. Otherwise eight buggy rules are tried on the raw tree.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction
from typing import Dict, List, Optional, Sequence, Tuple

import sympy as sp

from .ast_engine import UnsafeExpressionError, _addends, _n, const_value, parse_equation_to_ast, substitute, symbols_in, to_sympy, unparse
from .models import SvaraASTNode as Node

MISCONCEPTION_CODES = (
    "PARALLEL_SERIES_CONFUSION", "RECIPROCAL_INVERSION_OMITTED", "FRACTION_DENOMINATOR_ADD_ERROR", "SIGN_FLIP_ERROR",
    "DISTRIBUTIVE_EXPANSION_INCOMPLETE", "DIVISION_ONE_TERM_ONLY", "PERCENT_BASE_REVERSAL_DI", "WRONG_GIVEN_SUBSTITUTION",
)


@dataclass
class Verdict:
    valid: bool
    code: Optional[str] = None
    basis: str = ""  # equivalent | substitution | relation
    notes: List[str] = field(default_factory=list)


Values = Dict[str, Fraction]


def as_values(givens: Optional[Dict[str, float]]) -> Values:
    return {k: Fraction(str(v)) for k, v in (givens or {}).items()}


def _numerator(eq: Node) -> sp.Expr:
    return sp.fraction(sp.cancel(sp.together(to_sympy(eq))))[0]


def _proportional(a: sp.Expr, b: sp.Expr) -> bool:
    if a == 0 or b == 0:
        return a == b
    ratio = sp.cancel(a / b)
    return not ratio.free_symbols and ratio != 0


def _denominators(node: Node) -> List[Node]:
    out = [node.children[1]] if node.kind == "div" else []
    if node.kind == "pow" and (const_value(node.children[1]) or 0) < 0:
        out.append(node.children[0])
    for c in node.children:
        out += _denominators(c)
    return out


def equivalent(a: Node, b: Node, values: Values) -> bool:
    """Same solution set over the rationals, honouring denominators that must not vanish."""
    if a.kind != "eq" or b.kind != "eq":
        return False
    a, b = substitute(a, values), substitute(b, values)
    na, nb = _numerator(a), _numerator(b)
    if na == 0 and nb == 0:
        return True
    return _proportional(na, nb)


def scope_issue(equations: Sequence[Node], values: Values) -> Optional[str]:
    """Why these equations cannot be finished here, or None. The product solves one equation with one unknown and one answer.

    Saying so at the start matters: a learner who cannot skim ahead would otherwise do the work and only then hit a dead end.
    """
    unknown = {s for e in equations for s in symbols_in(e) if s not in values}
    if len(unknown) > 1:
        return "TWO_UNKNOWNS"
    if not unknown or not equations:
        return "NO_SINGLE_ANSWER"
    top = _numerator(substitute(equations[0], values))
    degree = sp.Poly(top, sp.Symbol(next(iter(unknown)))).degree() if top != 0 else 0
    return None if degree == 1 else "NOT_LINEAR" if degree > 1 else "NO_SINGLE_ANSWER"


def _same(a: Node | sp.Expr, b: Node | sp.Expr) -> bool:
    ea = to_sympy(a) if isinstance(a, Node) else a
    eb = to_sympy(b) if isinstance(b, Node) else b
    return sp.cancel(ea - eb) == 0


def _reciprocal_of(side: Node) -> Optional[Node]:
    return side.children[1] if side.kind == "div" and const_value(side.children[0]) == 1 else None


def _swap(node: Node, old: Node, new: Node) -> Node:
    if node is old:
        return new
    return _n(node.kind, node.value, *[_swap(c, old, new) for c in node.children])


def _walk(node: Node):
    yield node
    for c in node.children:
        yield from _walk(c)


def _try(fn) -> Optional[sp.Expr]:
    try:
        return fn()
    except (UnsafeExpressionError, ZeroDivisionError):
        return None


def diagnose(prev: Node, nxt: Node, values: Values, parallel: Optional[Tuple[float, float]] = None, di_base_final: Optional[Tuple[float, float]] = None) -> str:
    """Name the first buggy rule whose output is exactly the learner's line. `prev` and `nxt` are equations."""
    n_sub = substitute(nxt, values)
    nl, nr = to_sympy(n_sub.children[0]), to_sympy(n_sub.children[1])

    # WRONG_GIVEN_SUBSTITUTION: a known symbol received another known symbol's value
    names = [s for s in symbols_in(prev) if s in values]
    for s in names:
        for other in values:
            if other == s or values[other] == values[s]:
                continue
            for wrong in ({**values, s: values[other]}, {**values, s: values[other], other: values[s]}):
                cand = _try(lambda: _numerator(substitute(prev, wrong)))
                if cand is not None and cand != 0 and _proportional(cand, sp.fraction(sp.cancel(nl - nr))[0]):
                    if not _proportional(cand, _numerator(substitute(prev, values))):
                        return "WRONG_GIVEN_SUBSTITUTION"

    p = substitute(prev, values)
    if parallel is not None:
        total = sum((sp.Rational(str(r)) for r in parallel), sp.Integer(0))
        if _same(nr, total) or _same(nl, total):
            return "PARALLEL_SERIES_CONFUSION"

    for flip in (False, True):
        L, R = (p.children[1], p.children[0]) if flip else (p.children[0], p.children[1])
        l, r = (nr, nl) if flip else (nl, nr)
        recip = _reciprocal_of(L)
        if recip is not None:
            parts = [_reciprocal_of(t) for t in _addends(R)]
            if len(parts) >= 2 and all(x is not None for x in parts) and _same(recip, l) and _same(r, sp.Add(*[to_sympy(x) for x in parts])):
                return "PARALLEL_SERIES_CONFUSION"
            if _same(recip, l) and _same(R, r) and not _same(R, sp.Integer(1)):
                return "RECIPROCAL_INVERSION_OMITTED"
        # FRACTION_DENOMINATOR_ADD_ERROR
        terms = _addends(R)
        if len(terms) >= 2 and all(t.kind == "div" for t in terms) and _same(L, l):
            tops = [to_sympy(t.children[0]) for t in terms]
            bots = [to_sympy(t.children[1]) for t in terms]
            for buggy in (sp.Add(*tops) / sp.Add(*bots), 1 / sp.Add(*bots), sp.Add(*tops) / sp.Mul(*bots)):
                if _same(r, buggy) and not _same(R, r):
                    return "FRACTION_DENOMINATOR_ADD_ERROR"
        # SIGN_FLIP_ERROR: term vanished from this side and arrived with its sign unchanged
        side_terms = _addends(L)
        if len(side_terms) >= 2:
            for t in side_terms:
                e = to_sympy(t)
                if e != 0 and _same(l, to_sympy(L) - e) and _same(r, to_sympy(R) + e):
                    return "SIGN_FLIP_ERROR"
        # DISTRIBUTIVE_EXPANSION_INCOMPLETE
        for m in _walk(L):
            if m.kind != "mul":
                continue
            for gi, g in enumerate(m.children):
                if g.kind != "add":
                    continue
                rest = [c for j, c in enumerate(m.children) if j != gi]
                factor = rest[0] if len(rest) == 1 else _n("mul", None, *rest)
                for k in range(len(g.children)):
                    buggy = _n("add", None, *[_n("mul", None, factor, t) if j == k else t for j, t in enumerate(g.children)])
                    cand = _swap(L, m, buggy)
                    if _same(cand, l) and _same(R, r) and not _same(L, l):
                        return "DISTRIBUTIVE_EXPANSION_INCOMPLETE"
        # DIVISION_ONE_TERM_ONLY
        if len(side_terms) >= 2:
            for t in side_terms:
                coeff = to_sympy(t).as_coeff_Mul()[0]
                if coeff in (0, 1, -1) or to_sympy(t).is_Number:
                    continue
                if _same(l, to_sympy(L) - to_sympy(t) + to_sympy(t) / coeff) and _same(r, to_sympy(R) / coeff):
                    return "DIVISION_ONE_TERM_ONLY"

    # PERCENT_BASE_REVERSAL_DI: (new - old) / old computed with the other value as the base
    for side in (0, 1):
        for d in _walk(p.children[side]):
            if d.kind != "div" or d.children[0].kind != "add" or len(d.children[0].children) != 2:
                continue
            a, b = d.children[0].children
            if b.kind != "neg":
                continue
            b = b.children[0]
            other = a if _same(d.children[1], b) else b if _same(d.children[1], a) else None
            if other is None or _same(a, b) or to_sympy(other) == 0:
                continue
            cand = _n("eq", None, *[_swap(c, d, _n("div", None, d.children[0], other)) for c in p.children])
            if _proportional(_numerator(cand), sp.fraction(sp.cancel(nl - nr))[0]):
                return "PERCENT_BASE_REVERSAL_DI"
    if di_base_final is not None:
        base, final = (sp.Rational(str(x)) for x in di_base_final)
        if final != 0 and base != final and any(_same(x, (final - base) / final * 100) for x in (nl, nr)):
            return "PERCENT_BASE_REVERSAL_DI"

    # A proposed value that makes an earlier denominator vanish
    if n_sub.children[0].kind == "sym":
        c = const_value(n_sub.children[1])
        if c is not None:
            for d in _denominators(p):
                if sp.cancel(to_sympy(d).subs(sp.Symbol(n_sub.children[0].value), sp.Rational(c.numerator, c.denominator))) == 0:
                    return "DOMAIN_RESTRICTION_VIOLATED"
    return "GENERAL_NON_EQUIVALENT_STEP"


def verify_step(prev: Node, nxt: Node, values: Values, relations: Sequence[Node] = (), **hints) -> Verdict:
    """Verify `nxt` against the last valid line, then against the problem's stated relations."""
    if nxt.kind != "eq":
        raise UnsafeExpressionError("A derivation line needs an equals sign.", "NEEDS_EQUATION")
    _numerator(nxt)  # surfaces division by zero before anything is recorded
    if prev.kind == "eq":
        if equivalent(prev, nxt, {}):
            return Verdict(True, None, "equivalent")
        trivial = _numerator(nxt) == 0
        if values and not trivial and equivalent(prev, nxt, values):
            return Verdict(True, None, "substitution")
    else:
        trivial = _numerator(nxt) == 0
    if not trivial:
        for rel in relations:
            if equivalent(rel, nxt, {}) or (values and equivalent(rel, nxt, values)):
                return Verdict(True, None, "relation")
    if prev.kind != "eq":
        return Verdict(False, "GENERAL_NON_EQUIVALENT_STEP")
    return Verdict(False, diagnose(prev, nxt, values, hints.get("parallel"), hints.get("di_base_final")))


def solved_value(eq: Node) -> Optional[Tuple[str, Fraction]]:
    """('x', 7) for a fully evaluated line `x = 7` (or 7 = x); None while arithmetic remains."""
    if eq.kind != "eq":
        return None
    for s, v in ((0, 1), (1, 0)):
        side, val = eq.children[s], eq.children[v]
        core = val.children[0] if val.kind == "neg" else val
        if side.kind == "sym" and (core.kind == "num" or (core.kind == "div" and all(c.kind == "num" for c in core.children))):
            c = const_value(val)
            if c is not None:
                return side.value or "", c
    return None


def next_step_code(eq: Node, values: Values) -> str:
    """Strategic next-step category for the current line. Carries no numbers."""
    if eq.kind != "eq":
        return "NEXT_GENERAL"
    if solved_value(eq):
        return "NEXT_DONE"
    unknown = [s for s in symbols_in(eq) if s not in values]
    if any(s in values for s in symbols_in(eq)):
        return "NEXT_SUBSTITUTE"
    for side in eq.children:
        if side.kind not in ("num", "neg") and const_value(side) is not None and not (side.kind == "div" and all(c.kind == "num" for c in side.children)):
            return "NEXT_SIMPLIFY"
    holder = next((s for s in eq.children if any(u in symbols_in(s) for u in unknown)), None)
    if holder is None:
        return "NEXT_GENERAL"
    if holder.kind == "div" and any(u in symbols_in(holder.children[1]) for u in unknown):
        return "NEXT_INVERT"
    def has(n: Node) -> bool:
        return any(u in symbols_in(n) for u in unknown)

    if all(has(s) for s in eq.children):
        return "NEXT_GATHER_UNKNOWN"
    if holder.kind == "add" and sum(has(c) for c in holder.children) > 1:
        return "NEXT_COMBINE_UNKNOWN"
    if holder.kind == "add":
        return "NEXT_REMOVE_TERM"
    if any(n.kind == "mul" and any(c.kind == "add" for c in n.children) for n in _walk(holder)):
        return "NEXT_EXPAND_BRACKET"
    if holder.kind in ("mul", "div"):
        return "NEXT_DIVIDE_COEFFICIENT"
    return "NEXT_GENERAL"


def solve_targets(relations: Sequence[Node], values: Values) -> Values:
    """Values of every unknown fixed by the relations. Used only server-side, to know what a hint must not say."""
    known = dict(values)
    pending = list(relations)
    progress = True
    while pending and progress:
        progress = False
        for rel in list(pending):
            unknown = [s for s in symbols_in(rel) if s not in known]
            if len(unknown) == 1:
                x = sp.Symbol(unknown[0])
                try:
                    sols = [s for s in sp.solve(to_sympy(substitute(rel, known)), x) if s.is_Rational]
                except (NotImplementedError, UnsafeExpressionError):
                    sols = []
                if len(sols) == 1:
                    known[unknown[0]] = Fraction(int(sols[0].p), int(sols[0].q))
                    progress = True
            if len(unknown) <= 1:
                pending.remove(rel)
    return {k: v for k, v in known.items() if k not in values}


def check_step_and_diagnose_misconception(
    prev_expr: str, next_expr: str, allowed_symbols: List[str],
    parallel_resistors: Optional[Tuple[float, float]] = None, prose_givens: Optional[Dict[str, float]] = None,
    di_base_and_final: Optional[Tuple[float, float]] = None,
) -> Tuple[bool, Optional[str]]:
    """String-level v4 entry point: (is_valid, misconception_code)."""
    v = verify_step(parse_equation_to_ast(prev_expr, allowed_symbols), parse_equation_to_ast(next_expr, allowed_symbols), as_values(prose_givens),
                    parallel=parallel_resistors, di_base_final=di_base_and_final)
    return v.valid, v.code


__all__ = ["Verdict", "scope_issue", "verify_step", "equivalent", "diagnose", "solved_value", "next_step_code", "solve_targets", "as_values",
           "check_step_and_diagnose_misconception", "MISCONCEPTION_CODES", "unparse"]
