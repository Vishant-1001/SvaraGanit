"""Canonical SvaraAST builder, Safe Sanitizer, Structural Intent Executor, Structure-Sense Folder, LCA Step-Diff, and Indic Svara-Path Verbalizer."""

from __future__ import annotations

import re
from fractions import Fraction
from typing import Dict, List, Optional, Tuple
import sympy as sp

from .models import ASTIntent, LocaleCode, SvaraASTNode


class UnsafeExpressionError(ValueError):
    """Raised when an expression contains unsafe tokens, code-injection payloads, or illegal symbols."""


_SAFE_EXPR_CHARS = re.compile(r"^[A-Za-z0-9_+\-*/().=\s\^]+$")

_LEX_VOCAB: Dict[str, Dict[str, str]] = {
    "en": {
        "eq": "equals",
        "add": "plus",
        "sub": "minus",
        "mul": "times",
        "div_simple": "over",
        "frac_start": "start fraction",
        "frac_over": "over",
        "frac_end": "end fraction",
        "pow": "to the power",
        "sq": "squared",
        "neg": "negative",
        "chunk_frac": "Fraction Chunk",
        "chunk_group": "Expression Group",
        "changed_to": "changed to",
        "step_recorded": "Step recorded",
    },
    "hi": {
        "eq": "बराबर",
        "add": "जमा",
        "sub": "घटा",
        "mul": "गुणा",
        "div_simple": "बटा",
        "frac_start": "अंश आरंभ",
        "frac_over": "बटा हर",
        "frac_end": "भिन्न समाप्त",
        "pow": "की घात",
        "sq": "का वर्ग",
        "neg": "ऋण",
        "chunk_frac": "भिन्न खंड",
        "chunk_group": "व्यंजक समूह",
        "changed_to": "बदलकर बना",
        "step_recorded": "चरण दर्ज",
    },
    "ta": {
        "eq": "சமம்",
        "add": "கூட்டல்",
        "sub": "கழித்தல்",
        "mul": "பெருக்கல்",
        "div_simple": "கீழ்",
        "frac_start": "தொகுதி தொடக்கம்",
        "frac_over": "கீழ் பகுதி",
        "frac_end": "பின்னம் முடிவு",
        "pow": "அடுக்கு",
        "sq": "வர்க்கம்",
        "neg": "கழி",
        "chunk_frac": "பின்னப் பகுதி",
        "chunk_group": "கோவைத் தொகுதி",
        "changed_to": "மாறியது",
        "step_recorded": "படி பதிவு",
    },
}


def sanitize_math_expression(expr_str: str, allowed_symbols: Optional[List[str]] = None) -> str:
    """
    Whitelist-sanitize mathematical expressions before SymPy parsing (Fixes FGA-09 sympify eval injection).
    """
    if not isinstance(expr_str, str):
        raise UnsafeExpressionError("Expression must be a string.")
    cleaned = expr_str.strip()
    if not cleaned or len(cleaned) > 256:
        raise UnsafeExpressionError("Expression must be non-empty and <= 256 characters.")
    if "__" in cleaned:
        raise UnsafeExpressionError("Dunder tokens are strictly forbidden in mathematical expressions.")
    if not _SAFE_EXPR_CHARS.match(cleaned):
        raise UnsafeExpressionError(f"Expression contains disallowed characters: {expr_str!r}")

    # Normalize caret exponentiation (x^2 -> x**2) for user convenience
    cleaned = cleaned.replace("^", "**")

    identifiers = set(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", cleaned))
    forbidden_keywords = {"import", "eval", "exec", "lambda", "getattr", "setattr", "globals", "locals", "open"}
    if identifiers.intersection(forbidden_keywords):
        raise UnsafeExpressionError("Forbidden Python keyword detected in mathematical expression.")

    if allowed_symbols is not None:
        illegal = identifiers - set(allowed_symbols)
        if illegal:
            raise UnsafeExpressionError(
                f"Symbol(s) {sorted(illegal)} are not in the problem's allowed symbol table {allowed_symbols}."
            )
    return cleaned


def _leaf_count(node: SvaraASTNode) -> int:
    if not node.children:
        return 1
    return sum(_leaf_count(c) for c in node.children)


def _sympy_to_svara_node(expr: sp.Basic, path: str, depth: int) -> SvaraASTNode:
    if isinstance(expr, sp.Integer):
        val = int(expr)
        if val < 0:
            child = SvaraASTNode(node_id=f"{path}.0", kind="num", value=str(abs(val)))
            return SvaraASTNode(node_id=path, kind="neg", children=[child])
        return SvaraASTNode(node_id=path, kind="num", value=str(val))

    if isinstance(expr, sp.Float):
        frac = Fraction(str(expr)).limit_denominator(10_000)
        if frac.denominator == 1:
            return _sympy_to_svara_node(sp.Integer(frac.numerator), path, depth)
        val_s = str(float(expr)).rstrip("0").rstrip(".")
        if val_s.startswith("-"):
            child = SvaraASTNode(node_id=f"{path}.0", kind="num", value=val_s[1:])
            return SvaraASTNode(node_id=path, kind="neg", children=[child])
        return SvaraASTNode(node_id=path, kind="num", value=val_s)

    if isinstance(expr, sp.Rational) and not isinstance(expr, sp.Integer):
        p, q = int(expr.p), int(expr.q)
        is_neg = p < 0
        num_node = _sympy_to_svara_node(sp.Integer(abs(p)), f"{path}.num", depth + 1)
        den_node = _sympy_to_svara_node(sp.Integer(q), f"{path}.den", depth + 1)
        node = _attach_chunk_label(SvaraASTNode(node_id=path, kind="div", children=[num_node, den_node]), depth)
        if is_neg:
            return SvaraASTNode(node_id=path, kind="neg", children=[node])
        return node

    if isinstance(expr, sp.Symbol):
        return SvaraASTNode(node_id=path, kind="sym", value=str(expr))

    if isinstance(expr, sp.Pow):
        base, exp = expr.args
        if exp == -1:
            one = SvaraASTNode(node_id=f"{path}.num", kind="num", value="1")
            den = _sympy_to_svara_node(base, f"{path}.den", depth + 1)
            return _attach_chunk_label(SvaraASTNode(node_id=path, kind="div", children=[one, den]), depth)
        b_node = _sympy_to_svara_node(base, f"{path}.base", depth + 1)
        e_node = _sympy_to_svara_node(exp, f"{path}.exp", depth + 1)
        return _attach_chunk_label(SvaraASTNode(node_id=path, kind="pow", children=[b_node, e_node]), depth)

    if isinstance(expr, sp.Mul):
        num_factors: List[sp.Basic] = []
        den_factors: List[sp.Basic] = []
        is_neg = False
        for arg in expr.args:
            if arg == -1:
                is_neg = not is_neg
            elif isinstance(arg, sp.Rational) and not isinstance(arg, sp.Integer):
                if arg.p < 0:
                    is_neg = not is_neg
                if abs(int(arg.p)) != 1:
                    num_factors.append(sp.Integer(abs(int(arg.p))))
                den_factors.append(sp.Integer(int(arg.q)))
            elif isinstance(arg, sp.Integer) and int(arg) < 0:
                is_neg = not is_neg
                if abs(int(arg)) != 1:
                    num_factors.append(sp.Integer(abs(int(arg))))
            elif isinstance(arg, sp.Pow) and arg.args[1].is_Integer and int(arg.args[1]) < 0:
                exp_abs = abs(int(arg.args[1]))
                den_factors.append(arg.args[0] if exp_abs == 1 else sp.Pow(arg.args[0], exp_abs, evaluate=False))
            else:
                num_factors.append(arg)

        def _build_product(factors: List[sp.Basic], sub_path: str, d: int) -> SvaraASTNode:
            if not factors:
                return SvaraASTNode(node_id=sub_path, kind="num", value="1")
            if len(factors) == 1:
                return _sympy_to_svara_node(factors[0], sub_path, d)
            children = [_sympy_to_svara_node(f, f"{sub_path}.{i}", d + 1) for i, f in enumerate(factors)]
            return _attach_chunk_label(SvaraASTNode(node_id=sub_path, kind="mul", children=children), d)

        if den_factors:
            n_node = _build_product(num_factors, f"{path}.num", depth + 1)
            d_node = _build_product(den_factors, f"{path}.den", depth + 1)
            core = _attach_chunk_label(SvaraASTNode(node_id=path, kind="div", children=[n_node, d_node]), depth)
        else:
            core = _build_product(num_factors, path, depth)

        if is_neg:
            return SvaraASTNode(node_id=path, kind="neg", children=[core])
        return core

    if isinstance(expr, sp.Add):
        children = [_sympy_to_svara_node(a, f"{path}.{i}", depth + 1) for i, a in enumerate(expr.args)]
        return _attach_chunk_label(SvaraASTNode(node_id=path, kind="add", children=children), depth)

    return SvaraASTNode(node_id=path, kind="sym", value=str(expr))


def _attach_chunk_label(node: SvaraASTNode, depth: int) -> SvaraASTNode:
    if depth >= 1 and _leaf_count(node) >= 3:
        key = "chunk_frac" if node.kind == "div" else "chunk_group"
        node.chunk_label = {lang: _LEX_VOCAB[lang][key] for lang in ("en", "hi", "ta")}
    return node


def parse_equation_to_ast(expr_str: str, allowed_symbols: Optional[List[str]] = None) -> SvaraASTNode:
    """Parse an equation or expression into Canonical SvaraAST after strict token sanitization."""
    cleaned = sanitize_math_expression(expr_str, allowed_symbols=allowed_symbols)
    local_dict: Dict[str, sp.Symbol] = {}
    if allowed_symbols:
        for sym in allowed_symbols:
            local_dict[sym] = sp.Symbol(sym)
    else:
        for tok in set(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", cleaned)):
            local_dict[tok] = sp.Symbol(tok)

    if "=" in cleaned:
        parts = cleaned.split("=")
        if len(parts) != 2 or not parts[0].strip() or not parts[1].strip():
            raise ValueError(f"Expected single '=' with non-empty sides in equation, got: {expr_str}")
        lhs_sp = sp.sympify(parts[0].strip(), locals=local_dict, evaluate=False)
        rhs_sp = sp.sympify(parts[1].strip(), locals=local_dict, evaluate=False)
        lhs_ast = _sympy_to_svara_node(lhs_sp, "root.lhs", depth=1)
        rhs_ast = _sympy_to_svara_node(rhs_sp, "root.rhs", depth=1)
        return SvaraASTNode(node_id="root", kind="eq", children=[lhs_ast, rhs_ast])

    sp_expr = sp.sympify(cleaned, locals=local_dict, evaluate=False)
    return _sympy_to_svara_node(sp_expr, "root", depth=0)


def _format_num_clean(val: float) -> str:
    if float(val).is_integer():
        return str(int(round(val)))
    frac = Fraction(str(val)).limit_denominator(10_000)
    if abs(float(frac) - val) < 1e-9 and frac.denominator in (2, 4, 5, 8, 10, 100):
        return str(val).rstrip("0").rstrip(".")
    return f"({frac.numerator}/{frac.denominator})"


def _invert_side_str(side_str: str, local_dict: Dict[str, sp.Symbol]) -> str:
    """Invert one side of an equation cleanly (e.g., 1/R_p -> R_p; 3/12 -> 12/3; 1/4 -> 4)."""
    s = side_str.strip()
    m = re.fullmatch(r"([A-Za-z0-9_.]+)\s*/\s*([A-Za-z0-9_.]+)", s)
    if m:
        num_s, den_s = m.group(1), m.group(2)
        if num_s == "0":
            raise ValueError("Cannot invert zero.")
        if num_s == "1":
            return den_s
        return f"{den_s}/{num_s}"
    expr = sp.sympify(s, locals=local_dict, evaluate=True)
    if expr == 0:
        raise ValueError("Cannot invert zero.")
    inv = sp.simplify(sp.Integer(1) / expr)
    return str(inv)


def apply_ast_intent(
    current_expr: str,
    intent: ASTIntent,
    allowed_symbols: List[str],
    prose_givens: Optional[Dict[str, float]] = None,
) -> str:
    """
    Deterministically execute structural 4-Tile and spoken ASTIntent transformations (Fixes FGA-03).
    """
    if intent.action == "COMMIT_EXPRESSION":
        if not intent.operand_expr:
            raise ValueError("COMMIT_EXPRESSION requires a non-empty operand_expr.")
        return sanitize_math_expression(intent.operand_expr, allowed_symbols=allowed_symbols)

    cleaned_curr = sanitize_math_expression(current_expr, allowed_symbols=allowed_symbols)
    if "=" not in cleaned_curr:
        raise ValueError("Two-sided structural actions require an equation containing '='.")

    lhs_str, rhs_str = [p.strip() for p in cleaned_curr.split("=", 1)]
    local_dict = {s: sp.Symbol(s, positive=True) for s in allowed_symbols}

    if intent.action == "INVERT_BOTH_SIDES":
        new_lhs = _invert_side_str(lhs_str, local_dict)
        new_rhs = _invert_side_str(rhs_str, local_dict)
        return sanitize_math_expression(f"{new_lhs} = {new_rhs}", allowed_symbols=allowed_symbols)

    if intent.action == "SUBSTITUTE_GIVEN":
        givens = prose_givens or {}
        if not givens:
            raise ValueError("No known prose_givens available to substitute in this problem.")
        targets: Dict[str, float]
        if intent.target_symbol and intent.target_symbol.upper() != "ALL":
            if intent.target_symbol not in givens:
                raise ValueError(f"Symbol {intent.target_symbol!r} has no known given value in {sorted(givens)}.")
            targets = {intent.target_symbol: givens[intent.target_symbol]}
        else:
            targets = dict(givens)

        updated = cleaned_curr
        changed = False
        for sym in sorted(targets, key=len, reverse=True):
            pat = rf"(?<![A-Za-z0-9_]){re.escape(sym)}(?![A-Za-z0-9_])"
            if re.search(pat, updated):
                updated = re.sub(pat, _format_num_clean(targets[sym]), updated)
                changed = True
        if not changed:
            raise ValueError("None of the target given symbols appear in the current equation.")
        return sanitize_math_expression(updated, allowed_symbols=allowed_symbols)

    # Binary two-sided algebraic transformations: ADD/SUB/MUL/DIV_BOTH_SIDES
    if not intent.operand_expr:
        raise ValueError(f"{intent.action} requires an operand_expr.")
    op_clean = sanitize_math_expression(intent.operand_expr, allowed_symbols=allowed_symbols)
    op_sp = sp.sympify(op_clean, locals=local_dict, evaluate=True)
    lhs_sp = sp.sympify(lhs_str, locals=local_dict, evaluate=True)
    rhs_sp = sp.sympify(rhs_str, locals=local_dict, evaluate=True)

    if intent.action == "ADD_BOTH_SIDES":
        res_l, res_r = sp.simplify(lhs_sp + op_sp), sp.simplify(rhs_sp + op_sp)
    elif intent.action == "SUB_BOTH_SIDES":
        res_l, res_r = sp.simplify(lhs_sp - op_sp), sp.simplify(rhs_sp - op_sp)
    elif intent.action == "MUL_BOTH_SIDES":
        if op_sp == 0:
            raise ValueError("Multiplying both sides by zero destroys equation information.")
        res_l, res_r = sp.expand(lhs_sp * op_sp), sp.expand(rhs_sp * op_sp)
    elif intent.action == "DIV_BOTH_SIDES":
        if op_sp == 0:
            raise ValueError("Cannot divide both sides by zero.")
        res_l, res_r = sp.simplify(lhs_sp / op_sp), sp.simplify(rhs_sp / op_sp)
    else:
        raise ValueError(f"Unsupported ASTIntent action: {intent.action}")

    return sanitize_math_expression(f"{res_l} = {res_r}", allowed_symbols=allowed_symbols)


def verbalize_ast(
    node: SvaraASTNode,
    locale: LocaleCode = LocaleCode.HI,
    fold_chunks: bool = False,
    _depth: int = 0,
) -> str:
    """Deterministic Screen-Reader-Safe Indic & English clause-punctuated math verbalizer."""
    v = _LEX_VOCAB[locale.value]
    if fold_chunks and _depth >= 1 and node.chunk_label:
        return f"[{node.chunk_label[locale.value]}]"

    if node.kind in ("num", "sym"):
        return (node.value or "").replace("_", " ")

    if node.kind == "neg":
        return f"{v['neg']} {verbalize_ast(node.children[0], locale, fold_chunks, _depth + 1)}"

    if node.kind == "pow":
        base_s = verbalize_ast(node.children[0], locale, fold_chunks, _depth + 1)
        exp_node = node.children[1]
        if exp_node.kind == "num" and exp_node.value == "2":
            return f"{base_s} {v['sq']}"
        exp_s = verbalize_ast(exp_node, locale, fold_chunks, _depth + 1)
        return f"{base_s} {v['pow']} {exp_s}"

    if node.kind == "div":
        num_n, den_n = node.children[0], node.children[1]
        num_s = verbalize_ast(num_n, locale, fold_chunks, _depth + 1)
        den_s = verbalize_ast(den_n, locale, fold_chunks, _depth + 1)
        if _leaf_count(num_n) == 1 and _leaf_count(den_n) == 1:
            return f"{num_s} {v['div_simple']} {den_s}"
        return f"{v['frac_start']}, {num_s}; {v['frac_over']}, {den_s}; {v['frac_end']}"

    if node.kind == "mul":
        parts = [verbalize_ast(c, locale, fold_chunks, _depth + 1) for c in node.children]
        return f" {v['mul']} ".join(parts)

    if node.kind == "add":
        rendered: List[str] = []
        for idx, c in enumerate(node.children):
            if idx > 0 and c.kind == "neg":
                inner = verbalize_ast(c.children[0], locale, fold_chunks, _depth + 1)
                rendered.append(f", {v['sub']} {inner}")
            elif idx == 0:
                rendered.append(verbalize_ast(c, locale, fold_chunks, _depth + 1))
            else:
                rendered.append(f", {v['add']} {verbalize_ast(c, locale, fold_chunks, _depth + 1)}")
        return "".join(rendered)

    if node.kind == "eq":
        lhs = verbalize_ast(node.children[0], locale, fold_chunks, _depth + 1)
        rhs = verbalize_ast(node.children[1], locale, fold_chunks, _depth + 1)
        return f"{lhs} — {v['eq']} — {rhs}"

    return node.value or ""


def ast_to_mathml(node: SvaraASTNode) -> str:
    """Serialize SvaraASTNode to standard W3C Presentation MathML for NVDA+MathCAT / JAWS."""

    def _inner(n: SvaraASTNode) -> str:
        if n.kind == "num":
            return f"<mn>{n.value}</mn>"
        if n.kind == "sym":
            if "_" in (n.value or ""):
                base, sub = (n.value or "").split("_", 1)
                return f"<msub><mi>{base}</mi><mi>{sub}</mi></msub>"
            return f"<mi>{n.value}</mi>"
        if n.kind == "neg":
            return f"<mrow><mo>-</mo>{_inner(n.children[0])}</mrow>"
        if n.kind == "div":
            return f"<mfrac><mrow>{_inner(n.children[0])}</mrow><mrow>{_inner(n.children[1])}</mrow></mfrac>"
        if n.kind == "pow":
            return f"<msup><mrow>{_inner(n.children[0])}</mrow><mrow>{_inner(n.children[1])}</mrow></msup>"
        if n.kind == "mul":
            body = "<mo>&#x22C5;</mo>".join(_inner(c) for c in n.children)
            return f"<mrow>{body}</mrow>"
        if n.kind == "add":
            parts: List[str] = []
            for idx, c in enumerate(n.children):
                if idx > 0 and c.kind == "neg":
                    parts.append(f"<mo>-</mo>{_inner(c.children[0])}")
                elif idx == 0:
                    parts.append(_inner(c))
                else:
                    parts.append(f"<mo>+</mo>{_inner(c)}")
            return f"<mrow>{''.join(parts)}</mrow>"
        if n.kind == "eq":
            return f"<mrow>{_inner(n.children[0])}<mo>=</mo>{_inner(n.children[1])}</mrow>"
        return ""

    return f'<math xmlns="http://www.w3.org/1998/Math/MathML">{_inner(node)}</math>'


def _structural_signature(node: SvaraASTNode) -> str:
    if not node.children:
        return f"{node.kind}:{node.value}"
    return f"{node.kind}({','.join(_structural_signature(c) for c in node.children)})"


def estimate_syllables(text: str) -> int:
    tokens = re.findall(r"[\w\u0900-\u097F\u0B80-\u0BFF]+", text)
    total = 0
    for t in tokens:
        total += max(1, (len(t) + 2) // 3)
    return total


def compute_concise_step_diff(
    prev_ast: SvaraASTNode,
    next_ast: SvaraASTNode,
    locale: LocaleCode = LocaleCode.HI,
    max_syllables: int = 16,
) -> Tuple[str, int]:
    """Compute Lowest Common Ancestor (LCA) structural diff and emit <=16-syllable update."""
    v = _LEX_VOCAB[locale.value]
    if _structural_signature(prev_ast) == _structural_signature(next_ast):
        utter = v["step_recorded"]
        return utter, estimate_syllables(utter)

    changed_target = next_ast
    side_prefix = ""
    if prev_ast.kind == "eq" and next_ast.kind == "eq":
        lhs_same = _structural_signature(prev_ast.children[0]) == _structural_signature(next_ast.children[0])
        rhs_same = _structural_signature(prev_ast.children[1]) == _structural_signature(next_ast.children[1])
        if lhs_same and not rhs_same:
            changed_target = next_ast.children[1]
            side_prefix = {"en": "Right side", "hi": "दायाँ पक्ष", "ta": "வலது பக்கம்"}[locale.value]
        elif rhs_same and not lhs_same:
            changed_target = next_ast.children[0]
            side_prefix = {"en": "Left side", "hi": "बायाँ पक्ष", "ta": "இடது பக்கம்"}[locale.value]

    full_unfolded = verbalize_ast(next_ast, locale=locale, fold_chunks=False)
    spoken_changed = verbalize_ast(changed_target, locale=locale, fold_chunks=False)
    candidate = f"{side_prefix} {v['changed_to']}: {spoken_changed}".strip()
    if estimate_syllables(candidate) > max_syllables:
        folded = verbalize_ast(changed_target, locale=locale, fold_chunks=True)
        candidate = f"{side_prefix}: {folded}".strip()
    # Cognitive-Load Optimality Guard: when both sides changed into an ultra-short terminal equation (e.g. 'x = 7'),
    # speak the concise result directly rather than prepending a longer 'changed to:' wrapper!
    if changed_target is next_ast and estimate_syllables(full_unfolded) < estimate_syllables(candidate):
        return full_unfolded, estimate_syllables(full_unfolded)
    return candidate, estimate_syllables(candidate)
