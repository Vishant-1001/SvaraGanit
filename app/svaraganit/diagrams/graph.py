"""Circuit graph: electrical nets are nodes, components are edges. Exact comparison, reduction and equations."""

from __future__ import annotations

from dataclasses import dataclass, replace
from itertools import permutations
from typing import Dict, Iterable, List, Optional, Sequence, Tuple


@dataclass(frozen=True)
class Component:
    name: str
    kind: str  # resistor | battery
    u: int
    v: int
    value: Optional[float] = None


@dataclass
class Circuit:
    components: List[Component]

    @property
    def nodes(self) -> List[int]:
        return sorted({n for c in self.components for n in (c.u, c.v)})

    def degree(self, n: int) -> int:
        return sum((c.u == n) + (c.v == n) for c in self.components)

    def connected_parts(self) -> int:
        parent = {n: n for n in self.nodes}

        def find(a: int) -> int:
            while parent[a] != a:
                a = parent[a]
            return a

        for c in self.components:
            parent[find(c.u)] = find(c.v)
        return len({find(n) for n in parent})

    @property
    def cycle_rank(self) -> int:
        return len(self.components) - len(self.nodes) + self.connected_parts()

    def signature(self) -> Tuple[Tuple[str, ...], ...]:
        """Complete invariant: each named component touches exactly two nodes, so the name sets per node fix the graph."""
        return tuple(sorted(tuple(sorted(c.name for c in self.components for end in (c.u, c.v) if end == n)) for n in self.nodes))

    def relabel(self, mapping: Dict[str, str]) -> "Circuit":
        return Circuit([replace(c, name=mapping.get(c.name, c.name)) for c in self.components])


# ------------------------------------------------------------------ series-parallel structure
Tree = Tuple  # ("R", name) | ("S", [trees]) | ("P", [trees])


def reduce_network(circuit: Circuit) -> Optional[Tree]:
    """Series-parallel tree of the resistors seen from the battery, or None (bridge, short, several cells)."""
    cells = [c for c in circuit.components if c.kind == "battery"]
    if len(cells) != 1 or circuit.connected_parts() != 1:
        return None
    s, t = cells[0].u, cells[0].v
    edges: List[Tuple[int, int, Tree]] = [(c.u, c.v, ("R", c.name)) for c in circuit.components if c.kind == "resistor"]
    if s == t or any(u == v for u, v, _ in edges):
        return None

    def merge(kind: str, a: Tree, b: Tree) -> Tree:
        parts = [y for x in (a, b) for y in (x[1] if x[0] == kind else [x])]
        return (kind, parts)

    changed = True
    while changed and len(edges) > 1:
        changed = False
        for i in range(len(edges)):
            for j in range(i + 1, len(edges)):
                a, b = edges[i], edges[j]
                if {a[0], a[1]} == {b[0], b[1]}:
                    edges[i] = (a[0], a[1], merge("P", a[2], b[2]))
                    del edges[j]
                    changed = True
                    break
                shared = {a[0], a[1]} & {b[0], b[1]}
                if len(shared) == 1:
                    n = shared.pop()
                    if n not in (s, t) and sum(n in e[:2] for e in edges) == 2:
                        x = a[0] if a[1] == n else a[1]
                        y = b[0] if b[1] == n else b[1]
                        edges[i] = (x, y, merge("S", a[2], b[2]))
                        del edges[j]
                        changed = True
                        break
            if changed:
                break
    if len(edges) != 1 or {edges[0][0], edges[0][1]} != {s, t}:
        return None
    return edges[0][2]


def _names(tree: Tree) -> List[str]:
    return [tree[1]] if tree[0] == "R" else [n for t in tree[1] for n in _names(t)]


def parallel_sets(tree: Optional[Tree]) -> List[frozenset]:
    """Resistor names under each parallel node."""
    if tree is None or tree[0] == "R":
        return []
    own = [frozenset(_names(tree))] if tree[0] == "P" else []
    return own + [s for t in tree[1] for s in parallel_sets(t)]


def circuit_equations(circuit: Circuit) -> Tuple[List[str], List[str]]:
    """Equations implied by the structure, inner groups first, plus the symbols they introduce."""
    tree = reduce_network(circuit)
    if tree is None:
        return [], []
    eqs: List[str] = []
    new: List[str] = []
    n_par = len([s for s in parallel_sets(tree)])

    def walk(t: Tree, top: bool) -> str:
        if t[0] == "R":
            return t[1]
        parts = sorted(t[1], key=lambda x: _names(x)[0])
        names = [walk(p, False) for p in parts]
        if t[0] == "P":
            sym = "R_eq" if top else "R_p" if n_par == 1 else f"R_p{sum(x.startswith('R_p') for x in new) + 1}"
            eqs.append(f"1/{sym} = " + " + ".join(f"1/{x}" for x in names))
        else:
            sym = "R_eq" if top else f"R_s{sum(x.startswith('R_s') for x in new) + 1}"
            eqs.append(f"{sym} = " + " + ".join(names))
        new.append(sym)
        return sym

    total = walk(tree, True)
    cell = next(c for c in circuit.components if c.kind == "battery")
    eqs.append(f"I = {cell.name}/{total}")
    new.append("I")
    return eqs, new


def labelings(circuit: Circuit, names: Sequence[str], parallel_groups: Iterable[Iterable[str]], series: Iterable[str]) -> List[Circuit]:
    """Every distinct way to put the prose names on the traced resistors that agrees with what the prose says about them.

    One result means the prose and the pixels together determine the diagram. Several mean the labels are ambiguous.
    """
    slots = [c.name for c in circuit.components if c.kind == "resistor"]
    if len(slots) != len(names) or len(slots) > 6:
        return []
    groups = [frozenset(g) for g in parallel_groups]
    series = set(series)
    seen: Dict[Tuple, Circuit] = {}
    for perm in permutations(names):
        cand = circuit.relabel(dict(zip(slots, perm)))
        sig = cand.signature()
        if sig in seen:
            continue
        psets = parallel_sets(reduce_network(cand))
        if any(g not in psets for g in groups):
            continue
        if series and any(series & s for s in psets):
            continue
        seen[sig] = cand
    return list(seen.values())
