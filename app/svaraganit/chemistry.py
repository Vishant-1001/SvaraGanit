"""Chemical equations: read, count atoms, and check a choice of numbers. Fixed rules only. static/js/chem.js mirrors this file."""

from __future__ import annotations

import re
from fractions import Fraction
from math import gcd, lcm
from typing import Dict, List, Tuple

ELEMENTS = frozenset("""H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba
La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl Mc Lv Ts Og""".split())
MAX_NUMBER = 99
Counts = Dict[str, int]


class ChemistryError(ValueError):
    def __init__(self, message: str, code: str, detail: str = "") -> None:
        super().__init__(message)
        self.code, self.detail = code, detail


def atoms(formula: str) -> Counts:
    """'Ca(OH)2' -> {'Ca': 1, 'O': 2, 'H': 2}"""
    stack: List[Counts] = [{}]
    i = 0
    while i < len(formula):
        m = re.compile(r"\(|\)([0-9]*)|([A-Z][a-z]?)([0-9]*)").match(formula, i)
        if not m:
            raise ChemistryError("This is not a chemical formula.", "CHEM_SYNTAX", formula)
        i = m.end()
        if m.group(0) == "(":
            stack.append({})
            continue
        count = m.group(1) if m.group(2) is None else m.group(3)
        n = int(count) if count else 1
        if not 1 <= n <= 999:
            raise ChemistryError("This is not a chemical formula.", "CHEM_SYNTAX", formula)
        if m.group(2):
            if m.group(2) not in ELEMENTS:
                raise ChemistryError("There is no such element.", "CHEM_ELEMENT", m.group(2))
            part = {m.group(2): 1}
        else:
            if len(stack) < 2 or not stack[-1]:
                raise ChemistryError("This is not a chemical formula.", "CHEM_SYNTAX", formula)
            part = stack.pop()
        for e, k in part.items():
            stack[-1][e] = stack[-1].get(e, 0) + k * n
    if len(stack) != 1 or not stack[0]:
        raise ChemistryError("This is not a chemical formula.", "CHEM_SYNTAX", formula)
    return stack[0]


class Reaction:
    """A reaction without its numbers. The numbers are the learner's work."""

    def __init__(self, text: str) -> None:
        if len(text) > 200:
            raise ChemistryError("That is too long.", "TOO_LARGE")
        t = text.translate(str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789"))
        t = re.sub(r"\((?:s|l|g|aq)\)", "", t)
        sides = re.split(r"-+>|=+>|→|⟶|⇌|=", t)
        if len(sides) != 2:
            raise ChemistryError("Write an arrow between the two sides.", "CHEM_ARROW")
        parsed = [[re.sub(r"^[0-9]+\s*", "", x.strip()) for x in s.split("+")] for s in sides]
        self.left, self.right = parsed
        self.species = self.left + self.right
        if any(not x for x in self.species):
            raise ChemistryError("Something is missing beside a plus sign or the arrow.", "CHEM_EMPTY")
        if len(self.species) > 8:
            raise ChemistryError("That is too long.", "TOO_LARGE")
        self.counts = [atoms(x) for x in self.species]
        self.elements = list(dict.fromkeys(e for c in self.counts for e in c))
        self.answer = self._solve()

    def _solve(self) -> List[int]:
        """The one smallest set of whole numbers. A reaction with none, or with several, is refused."""
        n, k = len(self.species), len(self.left)
        rows = [[Fraction(c.get(e, 0) * (1 if i < k else -1)) for i, c in enumerate(self.counts)] for e in self.elements]
        pivots: List[int] = []
        r = 0
        for col in range(n):
            p = next((i for i in range(r, len(rows)) if rows[i][col]), None)
            if p is None:
                continue
            rows[r], rows[p] = rows[p], rows[r]
            lead = rows[r][col]
            rows[r] = [x / lead for x in rows[r]]
            for i in range(len(rows)):
                if i != r and rows[i][col]:
                    f = rows[i][col]
                    rows[i] = [a - f * b for a, b in zip(rows[i], rows[r])]
            pivots.append(col)
            r += 1
        free = [c for c in range(n) if c not in pivots]
        if len(free) == 1:
            v = [Fraction(0)] * n
            v[free[0]] = Fraction(1)
            for i, c in enumerate(pivots):
                v[c] = -rows[i][free[0]]
            if all(x > 0 for x in v):
                scale = lcm(*(x.denominator for x in v))
                whole = [int(x * scale) for x in v]
                g = gcd(*whole)
                whole = [x // g for x in whole]
                if max(whole) <= MAX_NUMBER:
                    return whole
        raise ChemistryError("This cannot be balanced in exactly one way.", "CHEM_NOT_BALANCEABLE")

    def totals(self, numbers: List[int]) -> Dict[str, Tuple[int, int]]:
        k = len(self.left)
        return {e: (sum(m * c.get(e, 0) for m, c in zip(numbers[:k], self.counts[:k])), sum(m * c.get(e, 0) for m, c in zip(numbers[k:], self.counts[k:]))) for e in self.elements}

    def state(self, numbers: List[int]) -> str:
        """balanced, not_lowest (balanced, but every number can be divided further) or unbalanced"""
        if len(numbers) != len(self.species) or not all(1 <= x <= MAX_NUMBER for x in numbers):
            raise ChemistryError("Each number must be from 1 to 99.", "CHEM_NUMBER")
        if any(a != b for a, b in self.totals(numbers).values()):
            return "unbalanced"
        return "balanced" if gcd(*numbers) == 1 else "not_lowest"

    def text(self, numbers: List[int] | None = None) -> str:
        ns = numbers or [1] * len(self.species)
        parts = [f"{'' if n == 1 else n}{s}" for n, s in zip(ns, self.species)]
        k = len(self.left)
        return f"{' + '.join(parts[:k])} -> {' + '.join(parts[k:])}"


__all__ = ["Reaction", "ChemistryError", "atoms", "ELEMENTS", "MAX_NUMBER"]
