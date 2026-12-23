"""Canonical SvaraAST: bounded parser, unparser, SymPy bridge, structural intents, speech, MathML and LCA step-diff.

User text is never handed to ``sympy.sympify`` or any evaluator. A small recursive-descent parser builds a
structure-preserving tree, and SymPy objects are constructed from that tree only.
The offline kernel (static/js/kernel.js) mirrors this module; tests/integration/test_kernel_parity.py holds them together.
"""

from __future__ import annotations

import re
from fractions import Fraction
from typing import Dict, Iterable, List, Optional, Tuple
from xml.sax.saxutils import escape

import sympy as sp

from .lexicon import LEX, VOCAB, clean_text, estimate_syllables, format_number, number_to_words  # noqa: F401
from .models import ASTIntent, LocaleCode, SvaraASTNode

MAX_LEN, MAX_NODES, MAX_DEPTH, MAX_DIGITS, MAX_EXPONENT = 256, 160, 24, 12, 10


class UnsafeExpressionError(ValueError):
    """Input is outside the supported mathematical grammar, symbol table, or size limits."""

    def __init__(self, message: str, code: str = "SYNTAX", detail: str = "") -> None:
        super().__init__(message)
        self.code = code
        self.detail = detail


Node = SvaraASTNode
_TOKEN = re.compile(r"\s*(?:(\d+(?:\.\d+)?|\.\d+)|([A-Za-z](?:[A-Za-z0-9]|_(?=[A-Za-z0-9]))*)|(\*\*|[-+*/^()=]))")
_UNICODE_OPS = {"×": "*", "⋅": "*", "·": "*", "÷": "/", "−": "-", "–": "-", "²": "^2", "³": "^3", "[": "(", "]": ")", "{": "(", "}": ")"}


def _n(kind: str, value: Optional[str] = None, *children: Node) -> Node:
    return Node(node_id="", kind=kind, value=value, children=list(children))  # type: ignore[arg-type]


def num(value: Fraction | int, prefer_decimal: bool = False) -> Node:
    value = Fraction(value)
    if value < 0:
        return _n("neg", None, num(-value, prefer_decimal))
    text = format_number(value, prefer_decimal)
    if "/" in text:
        p, q = text.split("/")
        return _n("div", None, _n("num", p), _n("num", q))
    return _n("num", text)


class _Parser:
    def __init__(self, text: str, allowed: Optional[Iterable[str]]) -> None:
        self.allowed = None if allowed is None else set(allowed)
        self.toks: List[Tuple[str, str]] = []
        self.i = self.depth = self.count = 0
        pos = 0
        while pos < len(text):
            if not text[pos:].strip():
                break
            m = _TOKEN.match(text, pos)
            if not m:
                bad = text[pos:].strip()[0]
                raise UnsafeExpressionError(f"Unsupported character {bad!r}.", "BAD_CHARACTER", bad)
            pos = m.end()
            if m.group(1):
                if len(m.group(1)) > MAX_DIGITS:
                    raise UnsafeExpressionError("Number is too long.", "TOO_LARGE")
                self.toks.append(("num", "0" + m.group(1) if m.group(1)[0] == "." else m.group(1)))
            elif m.group(2):
                self._symbols(m.group(2))
            else:
                self.toks.append(("op", "^" if m.group(3) == "**" else m.group(3)))

    def _symbols(self, name: str) -> None:
        if self.allowed is None or name in self.allowed:
            self.toks.append(("sym", name))
            return
        # "xy" means x*y when x and y are both known single-letter symbols
        if name.isalpha() and all(ch in self.allowed for ch in name):
            for ch in name:
                self.toks.append(("sym", ch))
            return
        raise UnsafeExpressionError(f"Symbol {name!r} is not in the problem's symbol table {sorted(self.allowed)}.", "UNKNOWN_SYMBOL", name)

    def peek(self) -> Tuple[str, str]:
        return self.toks[self.i] if self.i < len(self.toks) else ("end", "")

    def take(self, op: str) -> bool:
        if self.peek() == ("op", op):
            self.i += 1
            return True
        return False

    def make(self, kind: str, value: Optional[str] = None, *children: Node) -> Node:
        self.count += 1
        if self.count > MAX_NODES:
            raise UnsafeExpressionError("Expression has too many parts.", "TOO_LARGE")
        return _n(kind, value, *children)

    def expr(self) -> Node:
        self.depth += 1
        if self.depth > MAX_DEPTH:
            raise UnsafeExpressionError("Expression is nested too deeply.", "TOO_LARGE")
        terms = [self.term()]
        while True:
            if self.take("+"):
                t = self.term()
                if t.kind == "neg":
                    t.value = "paren"  # a + (-b) stays distinguishable from a - b
                terms.append(t)
            elif self.take("-"):
                terms.append(self.make("neg", None, self.term()))
            else:
                break
        self.depth -= 1
        return terms[0] if len(terms) == 1 else self.make("add", None, *terms)

    def term(self) -> Node:
        if self.take("-"):
            return self.make("neg", None, self.term())
        if self.take("+"):
            return self.term()
        node = self.power()
        fresh = False  # True while node is a product built in this loop, so a*(b*c) keeps its grouping
        while True:
            kind, val = self.peek()
            if self.take("*") or (kind == "sym") or (kind == "op" and val == "(") or (kind == "num" and self._prev_is_operand()):
                if kind == "num":
                    raise UnsafeExpressionError("Two numbers are next to each other without an operation.", "ADJACENT_NUMBERS")
                right = self.unary()
                if fresh and node.kind == "mul":
                    node.children.append(right)
                else:
                    node = self.make("mul", None, node, right)
                    fresh = True
            elif self.take("/"):
                node = self.make("div", None, node, self.unary())
                fresh = False
            else:
                return node

    def _prev_is_operand(self) -> bool:
        return self.i > 0 and (self.toks[self.i - 1][0] in ("num", "sym") or self.toks[self.i - 1][1] == ")")

    def unary(self) -> Node:
        if self.take("-"):
            return self.make("neg", None, self.unary())
        return self.power()

    def power(self) -> Node:
        base = self.atom()
        if self.take("^"):
            exp = self.unary()
            e = const_value(exp)
            if e is None or e.denominator != 1 or abs(e) > MAX_EXPONENT:
                raise UnsafeExpressionError(f"Powers must be whole numbers up to {MAX_EXPONENT}.", "BAD_EXPONENT")
            return self.make("pow", None, base, exp)
        return base

    def atom(self) -> Node:
        kind, val = self.peek()
        if kind in ("num", "sym"):
            self.i += 1
            return self.make(kind, val)
        if self.take("("):
            inner = self.expr()
            if not self.take(")"):
                raise UnsafeExpressionError("A bracket is not closed.", "BRACKET")
            return inner
        if kind == "end":
            raise UnsafeExpressionError("The expression is incomplete.", "INCOMPLETE")
        raise UnsafeExpressionError(f"Unexpected {val!r}.", "UNEXPECTED", val)


def _leaf_count(node: Node) -> int:
    return 1 if not node.children else sum(_leaf_count(c) for c in node.children)


_CHILD_NAMES = {"eq": ("lhs", "rhs"), "div": ("num", "den"), "pow": ("base", "exp")}


def _finish(node: Node, path: str, depth: int) -> Node:
    """Assign stable node ids and chunk labels."""
    node.node_id = path
    node.chunk_label = None
    if depth >= 1 and node.kind != "eq" and _leaf_count(node) >= 3:
        key = "chunk_frac" if node.kind == "div" else "chunk_group"
        node.chunk_label = {lang: VOCAB[lang][key] for lang in ("en", "hi", "ta")}
    names = _CHILD_NAMES.get(node.kind)
    for i, c in enumerate(node.children):
        _finish(c, f"{path}.{names[i] if names else i}", depth + 1)
    return node


def finish(node: Node) -> Node:
    return _finish(node, "root", 0)


def parse_equation_to_ast(expr_str: str, allowed_symbols: Optional[List[str]] = None) -> SvaraASTNode:
    """Parse an equation or expression into the canonical, structure-preserving SvaraAST."""
    if not isinstance(expr_str, str):
        raise UnsafeExpressionError("Expression must be text.")
    text = clean_text(expr_str).strip()
    for k, v in _UNICODE_OPS.items():
        text = text.replace(k, v)
    if not text or len(text) > MAX_LEN:
        raise UnsafeExpressionError(f"Expression must have 1 to {MAX_LEN} characters.", "INCOMPLETE" if not text else "TOO_LARGE")
    p = _Parser(text, allowed_symbols)
    node = p.expr()
    if p.take("="):
        node = p.make("eq", None, node, p.expr())
    if p.peek()[0] != "end":
        raise UnsafeExpressionError(f"Unexpected {p.peek()[1]!r}.", "UNEXPECTED", p.peek()[1])
    return finish(node)


def _wrap(s: str, yes: bool) -> str:
    return f"({s})" if yes else s


def needs_group(parent: str, child: Node, idx: int) -> bool:
    """Whether `child` must be bracketed under `parent`. Shared by text, speech, MathML and Braille."""
    k = child.kind
    if parent == "add":
        return k == "add" or (k == "neg" and (idx == -1 or child.value == "paren"))
    if parent == "neg":
        return k in ("add", "neg")
    if parent == "mul":
        return k in ("add", "neg", "mul") or (k == "div" and idx > 0)
    if parent == "pow":
        return k not in ("num", "sym")
    return False  # "div" draws its own boundary except in linear text


def unparse(node: Node) -> str:
    """Linear text that parses back to the same tree."""
    k, c = node.kind, node.children
    if k in ("num", "sym"):
        return node.value or ""
    if k == "eq":
        return f"{unparse(c[0])} = {unparse(c[1])}"
    if k == "neg":
        return "-" + _wrap(unparse(c[0]), needs_group("neg", c[0], 0))
    if k == "add":
        out = _wrap(unparse(c[0]), c[0].kind == "add")
        for i, t in enumerate(c[1:], 1):
            if t.kind == "neg" and t.value != "paren":
                out += " - " + _wrap(unparse(t.children[0]), needs_group("neg", t.children[0], 0))
            else:
                out += " + " + _wrap(unparse(t), needs_group("add", t, i))
        return out
    if k == "mul":
        return "*".join(_wrap(unparse(t), needs_group("mul", t, i)) for i, t in enumerate(c))
    if k == "div":
        return f"{_wrap(unparse(c[0]), c[0].kind in ('add', 'neg'))}/{_wrap(unparse(c[1]), c[1].kind in ('add', 'neg', 'mul', 'div'))}"
    if k == "pow":
        return f"{_wrap(unparse(c[0]), needs_group('pow', c[0], 0))}^{_wrap(unparse(c[1]), c[1].kind != 'num')}"
    raise UnsafeExpressionError(f"Unknown node {k}")


def sanitize_math_expression(expr_str: str, allowed_symbols: Optional[List[str]] = None) -> str:
    """Validate against grammar, limits and symbol table; return canonical text."""
    return unparse(parse_equation_to_ast(expr_str, allowed_symbols))


def symbols_in(node: Node) -> List[str]:
    out: List[str] = []

    def walk(n: Node) -> None:
        if n.kind == "sym" and n.value not in out:
            out.append(n.value or "")
        for c in n.children:
            walk(c)

    walk(node)
    return out


def const_value(node: Node) -> Optional[Fraction]:
    """Exact value of a symbol-free expression, or None."""
    k, c = node.kind, node.children
    if k == "num":
        return Fraction(node.value)
    if k in ("sym", "eq"):
        return None
    vals = [const_value(x) for x in c]
    if any(v is None for v in vals):
        return None
    if k == "neg":
        return -vals[0]
    if k == "add":
        return sum(vals, Fraction(0))
    if k == "mul":
        r = Fraction(1)
        for v in vals:
            r *= v
        return r
    if k == "div":
        if vals[1] == 0:
            raise UnsafeExpressionError("Division by zero is not defined.", "DIVIDE_BY_ZERO")
        return vals[0] / vals[1]
    if vals[1].denominator != 1 or abs(vals[1]) > MAX_EXPONENT:
        return None
    if vals[0] == 0 and vals[1] < 0:
        raise UnsafeExpressionError("Division by zero is not defined.", "DIVIDE_BY_ZERO")
    return vals[0] ** int(vals[1])


def to_sympy(node: Node) -> sp.Expr:
    """Build an exact SymPy expression from a validated tree (never from text)."""
    k, c = node.kind, node.children
    if k == "num":
        f = Fraction(node.value)
        return sp.Rational(f.numerator, f.denominator)
    if k == "sym":
        return sp.Symbol(node.value)
    a = [to_sympy(x) for x in c]
    if k == "neg":
        return -a[0]
    if k == "add":
        return sp.Add(*a)
    if k == "mul":
        return sp.Mul(*a)
    if k == "div":
        if a[1] == 0:
            raise UnsafeExpressionError("Division by zero is not defined.", "DIVIDE_BY_ZERO")
        return a[0] / a[1]
    if k == "pow":
        if a[0] == 0 and a[1] < 0:
            raise UnsafeExpressionError("Division by zero is not defined.", "DIVIDE_BY_ZERO")
        return a[0] ** a[1]
    if k == "eq":
        return a[0] - a[1]
    raise UnsafeExpressionError(f"Unknown node {k}")


def substitute(node: Node, values: Dict[str, Fraction | float | str], used: Optional[List[str]] = None) -> Node:
    """Replace symbols with exact values, preserving the surrounding structure."""
    if node.kind == "sym" and node.value in values:
        if used is not None and node.value not in used:
            used.append(node.value)
        return num(Fraction(str(values[node.value])), prefer_decimal=True)
    return _n(node.kind, node.value, *[substitute(c, values, used) for c in node.children])


# ------------------------------------------------------------------ terms: (coefficient, numerator factors, denominator factors)
Term = Tuple[Fraction, List[Node], List[Node]]


def _to_term(node: Node) -> Term:
    k, c = node.kind, node.children
    if k == "num":
        return Fraction(node.value), [], []
    if k == "neg":
        f, a, b = _to_term(c[0])
        return -f, a, b
    if k == "mul":
        f, a, b = Fraction(1), [], []
        for x in c:
            f2, a2, b2 = _to_term(x)
            f, a, b = f * f2, a + a2, b + b2
        return f, a, b
    if k == "div":
        f, a, b = _to_term(c[0])
        g, a2, b2 = _to_term(c[1])
        if g == 0:
            raise UnsafeExpressionError("Division by zero is not defined.", "DIVIDE_BY_ZERO")
        return f / g, a + b2, b + a2
    return Fraction(1), [node], []


def _cancel(t: Term) -> Term:
    f, a, b = t
    a, b = list(a), list(b)
    for x in list(a):
        key = unparse(x)
        hit = next((y for y in b if unparse(y) == key), None)
        if hit is not None:
            a.remove(x)
            b.remove(hit)
    return f, a, b


def _key(t: Term) -> str:
    return "*".join(sorted(unparse(x) for x in t[1])) + "/" + "*".join(sorted(unparse(x) for x in t[2]))


def _from_term(t: Term, dec: bool) -> Node:
    f, a, b = t
    if f == 0:
        return num(0)
    mag = abs(f)
    text = format_number(mag, dec)
    p, q = (text.split("/") + ["1"])[:2]
    top = ([_n("num", p)] if p != "1" or not a else []) + a
    bot = ([_n("num", q)] if q != "1" else []) + b
    node = top[0] if len(top) == 1 else _n("mul", None, *top)
    if bot:
        node = _n("div", None, node, bot[0] if len(bot) == 1 else _n("mul", None, *bot))
    return _n("neg", None, node) if f < 0 else node


def _addends(node: Node) -> List[Node]:
    return [y for x in node.children for y in _addends(x)] if node.kind == "add" else [node]


def _join(nodes: List[Node]) -> Node:
    flat = [y for x in nodes for y in _addends(x)]
    flat = [x for x in flat if not (x.kind == "num" and Fraction(x.value) == 0)]
    return num(0) if not flat else flat[0] if len(flat) == 1 else _n("add", None, *flat)


def _has_decimal(node: Node) -> bool:
    return (node.kind == "num" and "." in (node.value or "")) or any(_has_decimal(c) for c in node.children)


def _side_add(side: Node, op: Node, sign: int, dec: bool) -> Node:
    terms = _addends(side)
    for o in _addends(op):
        f, a, b = _cancel(_to_term(o))
        o_term: Term = (f * sign, a, b)
        for i, t in enumerate(terms):
            tt = _cancel(_to_term(t))
            if _key(tt) == _key(o_term):
                terms[i] = _from_term((tt[0] + o_term[0], tt[1], tt[2]), dec)
                break
        else:
            terms.append(_from_term(o_term, dec))
    return _join(terms)


def _side_scale(side: Node, op: Node, divide: bool, dec: bool) -> Node:
    f, a, b = _to_term(op)
    if divide:
        f, a, b = 1 / f, b, a
    out = []
    for t in _addends(side):
        g, c, d = _to_term(t)
        out.append(_from_term(_cancel((f * g, c + a, d + b)), dec))
    return _join(out)


def _invert(side: Node) -> Node:
    if const_value(side) == 0:
        raise UnsafeExpressionError("Zero has no reciprocal, so this side cannot be inverted.", "DIVIDE_BY_ZERO")
    if side.kind == "neg":
        return _n("neg", None, _invert(side.children[0]))
    if side.kind == "div":
        top, bot = side.children
        return bot if top.kind == "num" and Fraction(top.value) == 1 else _n("div", None, bot, top)
    return _n("div", None, _n("num", "1"), side)


def apply_intent_node(current: Node, intent: ASTIntent, allowed_symbols: List[str], givens: Optional[Dict[str, float]] = None, simplify: bool = True) -> Node:
    act = intent.action
    if act == "COMMIT_EXPRESSION":
        if not intent.operand_expr:
            raise UnsafeExpressionError("Type or speak an expression first.", "INCOMPLETE")
        return parse_equation_to_ast(intent.operand_expr, allowed_symbols)
    if current.kind != "eq":
        raise UnsafeExpressionError("This action needs an equation with an equals sign.", "NEEDS_EQUATION")
    lhs, rhs = current.children
    if act == "INVERT_BOTH_SIDES":
        return finish(_n("eq", None, _invert(lhs), _invert(rhs)))
    if act == "SUBSTITUTE_GIVEN":
        known = dict(givens or {})
        if not known:
            raise UnsafeExpressionError("This problem has no known values to substitute.", "NO_GIVENS")
        target = intent.target_symbol
        if target and target.upper() != "ALL":
            if target not in known:
                raise UnsafeExpressionError(f"No value is given for {target}.", "NO_GIVENS", target)
            known = {target: known[target]}
        used: List[str] = []
        out = substitute(current, known, used)
        if not used:
            raise UnsafeExpressionError("None of the known symbols appear in this line.", "NO_GIVENS")
        return finish(out)
    if not intent.operand_expr:
        raise UnsafeExpressionError("Enter the number or term to use on both sides.", "NEEDS_OPERAND")
    op = parse_equation_to_ast(intent.operand_expr, allowed_symbols)
    if op.kind == "eq":
        raise UnsafeExpressionError("The operand must not contain an equals sign.", "NEEDS_OPERAND")
    value = const_value(op)
    if act in ("MUL_BOTH_SIDES", "DIV_BOTH_SIDES") and (value == 0 or to_sympy(op).is_zero or sp.cancel(to_sympy(op)) == 0):
        raise UnsafeExpressionError(
            "Dividing by zero is not defined." if act == "DIV_BOTH_SIDES" else "Multiplying both sides by zero destroys the equation.", "DIVIDE_BY_ZERO")
    if not simplify:
        def literal(side: Node) -> Node:
            if act == "ADD_BOTH_SIDES":
                extra = op.model_copy(deep=True)
                if extra.kind == "neg":
                    extra.value = "paren"
                return _n("add", None, *([*side.children] if side.kind == "add" else [side]), extra)
            if act == "SUB_BOTH_SIDES":
                return _n("add", None, *([*side.children] if side.kind == "add" else [side]), _n("neg", None, op))
            if act == "MUL_BOTH_SIDES":
                return _n("mul", None, *([*side.children] if side.kind == "mul" else [side]), op)
            return _n("div", None, side, op)
        return finish(_n("eq", None, literal(lhs), literal(rhs)))
    dec = _has_decimal(current) or _has_decimal(op)
    if act in ("ADD_BOTH_SIDES", "SUB_BOTH_SIDES"):
        sign = 1 if act == "ADD_BOTH_SIDES" else -1
        return finish(_n("eq", None, _side_add(lhs, op, sign, dec), _side_add(rhs, op, sign, dec)))
    if act in ("MUL_BOTH_SIDES", "DIV_BOTH_SIDES"):
        div = act == "DIV_BOTH_SIDES"
        return finish(_n("eq", None, _side_scale(lhs, op, div, dec), _side_scale(rhs, op, div, dec)))
    raise UnsafeExpressionError(f"Unsupported action {act}.")


def apply_ast_intent(current_expr: str, intent: ASTIntent, allowed_symbols: List[str], prose_givens: Optional[Dict[str, float]] = None, simplify: bool = True) -> str:
    """Execute a structural action on both sides. ``simplify=False`` (exam slate) records the operation literally."""
    if intent.action == "COMMIT_EXPRESSION":
        return unparse(apply_intent_node(_n("num", "0"), intent, allowed_symbols))
    current = parse_equation_to_ast(current_expr, allowed_symbols)
    text = unparse(apply_intent_node(current, intent, allowed_symbols, prose_givens, simplify))
    return sanitize_math_expression(text, allowed_symbols)


# ---------------------------------------------------------------------------------------------- speech
def _sym_speech(name: str, v: Dict[str, str]) -> str:
    base, _, sub = name.partition("_")
    return f"{v['angle'] if base == 'angle' else base} {sub}".strip()


def verbalize_ast(node: SvaraASTNode, locale: LocaleCode = LocaleCode.HI, fold_chunks: bool = False, _depth: int = 0) -> str:
    """Unambiguous spoken form. Grouping is always voiced, so 3(x+2) and 3x+2 never sound the same."""
    lang = locale.value
    v = VOCAB[lang]
    if fold_chunks and _depth >= 1 and node.chunk_label:
        return f"[{node.chunk_label[lang]}]"

    def say(n: Node, group: bool = False) -> str:
        s = verbalize_ast(n, locale, fold_chunks, _depth + 1)
        return f"{v['grp_open']} {s}, {v['grp_close']}" if group and not s.startswith("[") else s

    k, c = node.kind, node.children
    if k == "num":
        return node.value or ""
    if k == "sym":
        return _sym_speech(node.value or "", v)
    if k == "neg":
        return f"{v['neg']} {say(c[0], needs_group('neg', c[0], 0))}"
    if k == "pow":
        base = say(c[0], needs_group("pow", c[0], 0))
        if c[1].kind == "num" and c[1].value == "2":
            return f"{base} {v['sq']}"
        if c[1].kind == "num":
            return f"{base} {v['pow']} {say(c[1])}"
        return f"{base} {v['pow_start']} {say(c[1])}, {v['grp_close']}"
    if k == "div":
        if all(x.kind in ("num", "sym") for x in c):
            return f"{say(c[0])} {v['div_simple']} {say(c[1])}"
        return f"{v['frac_start']}, {say(c[0])}; {v['frac_over']}, {say(c[1])}; {v['frac_end']}"
    if k == "mul":
        return f" {v['mul']} ".join(say(x, needs_group("mul", x, i)) for i, x in enumerate(c))
    if k == "add":
        out = say(c[0], c[0].kind == "add")
        for i, x in enumerate(c[1:], 1):
            if x.kind == "neg" and x.value != "paren":
                inner = x.children[0]
                out += f", {v['sub']} {say(inner, needs_group('neg', inner, 0))}"
            else:
                out += f", {v['add']} {say(x, needs_group('add', x, i))}"
        return out
    if k == "eq":
        return f"{say(c[0])} — {v['eq']} — {say(c[1])}"
    return node.value or ""


# ---------------------------------------------------------------------------------------------- MathML
def ast_to_mathml(node: SvaraASTNode) -> str:
    """W3C presentation MathML with explicit brackets wherever the tree groups."""

    def fence(s: str, yes: bool) -> str:
        return f"<mrow><mo>(</mo>{s}<mo>)</mo></mrow>" if yes else s

    def m(n: Node) -> str:
        k, c = n.kind, n.children
        if k == "num":
            return f"<mn>{escape(n.value or '')}</mn>"
        if k == "sym":
            base, _, sub = (n.value or "").partition("_")
            if base == "angle" and sub:
                return f"<mrow><mo>&#x2220;</mo><mi>{escape(sub)}</mi></mrow>"
            if sub:
                tag = "mn" if sub.isdigit() else "mi"
                return f"<msub><mi>{escape(base)}</mi><{tag}>{escape(sub)}</{tag}></msub>"
            return f"<mi>{escape(base)}</mi>"
        if k == "neg":
            return f"<mrow><mo>-</mo>{fence(m(c[0]), needs_group('neg', c[0], 0))}</mrow>"
        if k == "div":
            return f"<mfrac>{m(c[0])}{m(c[1])}</mfrac>"
        if k == "pow":
            return f"<msup>{fence(m(c[0]), needs_group('pow', c[0], 0))}{m(c[1])}</msup>"
        if k == "mul":
            body = "<mo>&#x22C5;</mo>".join(fence(m(x), needs_group("mul", x, i) and x.kind != "div") for i, x in enumerate(c))
            return f"<mrow>{body}</mrow>"
        if k == "add":
            out = fence(m(c[0]), c[0].kind == "add")
            for i, x in enumerate(c[1:], 1):
                if x.kind == "neg" and x.value != "paren":
                    inner = x.children[0]
                    out += f"<mo>-</mo>{fence(m(inner), needs_group('neg', inner, 0))}"
                else:
                    out += f"<mo>+</mo>{fence(m(x), needs_group('add', x, i))}"
            return f"<mrow>{out}</mrow>"
        return f"<mrow>{m(c[0])}<mo>=</mo>{m(c[1])}</mrow>"

    return f'<math xmlns="http://www.w3.org/1998/Math/MathML">{m(node)}</math>'


# ---------------------------------------------------------------------------------------------- step diff
def _structural_signature(node: SvaraASTNode) -> str:
    return unparse(node)


def lowest_changed_node(prev: Node, nxt: Node) -> Tuple[Node, List[str]]:
    """Descend while exactly one child differs: returns the lowest common changed subtree and its path."""
    path: List[str] = []
    while prev.kind == nxt.kind and prev.children and len(prev.children) == len(nxt.children):
        changed = [i for i, (a, b) in enumerate(zip(prev.children, nxt.children)) if unparse(a) != unparse(b)]
        if len(changed) != 1:
            break
        i = changed[0]
        names = {"eq": ("left", "right"), "div": ("numerator", "denominator"), "pow": ("base", "exponent")}.get(nxt.kind)
        path.append(names[i] if names else "" if nxt.kind == "neg" else f"term {i + 1}")
        prev, nxt = prev.children[i], nxt.children[i]
    return nxt, [p for p in path if p]


def _values_put_in(prev: Node, nxt: Node) -> List[Tuple[Node, Node]]:
    """The (symbol, number) pairs when `nxt` is `prev` with symbols replaced by numbers and nothing else changed."""
    seen: Dict[str, Tuple[Node, Node]] = {}
    kept: set = set()

    def walk(a: Node, b: Node) -> bool:
        if unparse(a) == unparse(b):
            kept.update(_symbols_in(a))
            return True
        if a.kind == "sym" and (b.kind == "num" or (b.kind == "neg" and b.children[0].kind == "num")):
            return unparse(seen.setdefault(unparse(a), (a, b))[1]) == unparse(b)
        return a.kind == b.kind and bool(a.children) and len(a.children) == len(b.children) and all(walk(x, y) for x, y in zip(a.children, b.children))

    return list(seen.values()) if walk(prev, nxt) and not kept & set(seen) else []


def _symbols_in(node: Node) -> List[str]:
    return [unparse(node)] if node.kind == "sym" else [s for c in node.children for s in _symbols_in(c)]


def _occurrences(node: Node, text: str) -> int:
    return (unparse(node) == text) + sum(_occurrences(c, text) for c in node.children)


def _same_move(prev: Node, nxt: Node) -> Optional[Node]:
    """The term added to or taken from the end of both sides, when that is the whole change."""
    tails = []
    for a, b in zip(prev.children, nxt.children):
        old = a.children if a.kind == "add" else [a]
        if b.kind != "add" or len(b.children) != len(old) + 1 or [unparse(x) for x in b.children[:-1]] != [unparse(x) for x in old]:
            return None
        tails.append(b.children[-1])
    return tails[0] if len(tails) == 2 and unparse(tails[0]) == unparse(tails[1]) else None


def _short_descriptions(prev: Node, nxt: Node, locale: LocaleCode) -> List[str]:
    """Shorter wordings that still state the whole change. Used only when the usual wording is over the budget."""
    v = VOCAB[locale.value]

    def say(n: Node) -> str:
        return verbalize_ast(n, locale, False)

    out: List[str] = []
    pairs = _values_put_in(prev, nxt)
    if pairs:
        out.append(", ".join(f"{say(a)} {v['is']} {say(b)}" for a, b in pairs))
    move = _same_move(prev, nxt)
    if move is not None:
        minus = move.kind == "neg" and move.value != "paren"
        out.append(f"{v['both']} {v['sub' if minus else 'add']} {say(move.children[0] if minus else move)}")
    old, new = prev, nxt
    while old.kind == new.kind and old.children and len(old.children) == len(new.children):
        ch = [i for i, (a, b) in enumerate(zip(old.children, new.children)) if unparse(a) != unparse(b)]
        if len(ch) != 1:
            break
        old, new = old.children[ch[0]], new.children[ch[0]]
    if old is not prev and _occurrences(prev, unparse(old)) == 1:  # naming the old part is clear only if it appears once
        out.append(f"{say(old)} {v['changed_to']} {say(new)}")
    return out


def compute_concise_step_diff(prev_ast: SvaraASTNode, next_ast: SvaraASTNode, locale: LocaleCode = LocaleCode.HI, max_syllables: int = 16) -> Tuple[str, int]:
    """Concise change announcement from the lowest changed subtree.

    The syllable budget is met by climbing down to the change, then by describing the move, and only then by folding named chunks.
    Content is never truncated: if the shortest faithful phrase is longer than the budget it is spoken in full.
    """
    lang = locale.value
    v = VOCAB[lang]
    if unparse(prev_ast) == unparse(next_ast):
        return v["step_recorded"], estimate_syllables(v["step_recorded"], lang)
    target, path = lowest_changed_node(prev_ast, next_ast)

    def phrase(t: Node, p: List[str], fold: bool) -> str:
        where = ", ".join(f"{v['term']} {x.split()[1]}" if x.startswith("term") else v[x] for x in p)
        body = verbalize_ast(t, locale, fold)
        return f"{where} {v['changed_to']}: {body}" if where else body

    options = [phrase(target, path, False)]
    if len(path) > 1:  # naming the whole side can be shorter than naming a deep position
        options.append(phrase(next_ast.children[0 if path[0] == "left" else 1], path[:1], False))
    options.append(verbalize_ast(next_ast, locale, False))
    best = min(options, key=lambda s: estimate_syllables(s, lang))
    if estimate_syllables(best, lang) > max_syllables:
        best = min([best, *_short_descriptions(prev_ast, next_ast, locale)], key=lambda s: estimate_syllables(s, lang))
    if estimate_syllables(best, lang) > max_syllables:
        folded = phrase(target, path, True)
        if target.chunk_label and not path:
            folded = verbalize_ast(target, locale, True)
        if estimate_syllables(folded, lang) < estimate_syllables(best, lang):
            best = folded
    return best, estimate_syllables(best, lang)
