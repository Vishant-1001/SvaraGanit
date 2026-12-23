"""Diagram compilation. Tier 1 is issued only when independent sources agree on the complete labelled graph.

Sources: pixels (always), prose givens and stated relations, vector text labels (SVG), and an optional AI proposal.
The cycle rank is recorded as evidence and is never sufficient on its own.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field, replace
from typing import Dict, List, Optional, Tuple

import numpy as np

from ..models import MSEGScene, ProseGivens, SceneEdge, SceneNode, VerificationTier
from .geometry import drawn_angles, find_triangle
from .graph import Circuit, Component, circuit_equations, labelings, parallel_sets, reduce_network
from .pixel_topology import Trace, trace_circuit
from .preprocessing import ImageError, binarise, image_from_bytes  # noqa: F401
from .svg_import import render_svg

HARD = {"NO_INK", "NO_COMPONENTS_FOUND", "OPEN_TERMINAL", "UNRECOGNISED_SYMBOL_OR_SHORT", "UNSUPPORTED_STROKES", "LOW_CONTRAST", "BLURRED",
        "OUTLINE_NOT_CLOSED", "NOT_A_TRIANGLE", "EXTRA_LINES_IN_FIGURE", "NO_BATTERY_FOUND", "NOT_SERIES_PARALLEL", "ANGLE_SUM_INVARIANT_VIOLATION",
        "TRIANGLE_INEQUALITY_VIOLATION", "NON_POSITIVE_COMPONENT", "DISCONNECTED"}


@dataclass
class DiagramResult:
    scene: MSEGScene
    circuit: Optional[Circuit] = None
    equations: List[str] = field(default_factory=list)
    new_symbols: List[str] = field(default_factory=list)
    alternatives: List[Dict[str, object]] = field(default_factory=list)


def _circuit(t: Trace) -> Circuit:
    comps = [Component(f"?R{i + 1}", "resistor", r.ends[0], r.ends[1]) for i, r in enumerate(t.resistors)]
    comps += [Component("V" if len(t.batteries) == 1 else f"?V{i + 1}", "battery", b.ends[0], b.ends[1]) for i, b in enumerate(t.batteries)]
    return Circuit(comps)


_LABEL = re.compile(r"\b(R|V)\s*_?\s*(\d+|[a-z])?\b")
_VALUE = re.compile(r"(\d+(?:\.\d+)?)\s*(Ω|ohms?|ओम|ஓம்|V\b|volts?)", re.I)


def _attach_labels(t: Trace, texts: List[Tuple[float, float, str]], issues: List[str]) -> Tuple[Dict[str, str], Dict[str, float]]:
    """Give each text label to the nearest component; a tie or a second name is an ambiguity."""
    names: Dict[str, str] = {}
    values: Dict[str, float] = {}
    comps = [(f"?R{i + 1}", r) for i, r in enumerate(t.resistors)] + [("V" if len(t.batteries) == 1 else f"?V{i + 1}", b) for i, b in enumerate(t.batteries)]

    def dist(c, x: float, y: float) -> float:
        y0, x0, y1, x1 = c.box
        return float(np.hypot(max(x0 - x, 0, x - x1), max(y0 - y, 0, y - y1)))

    for x, y, s in texts:
        name, val = _LABEL.search(s), _VALUE.search(s)
        if not name and not val:
            continue
        want = "battery" if (name and name.group(1) == "V") or (not name and val and val.group(2).lower().startswith("v")) else "resistor"
        pool = sorted(((dist(c, x, y), k) for k, c in comps if (k.startswith("?R")) == (want == "resistor")), key=lambda p: p[0])
        if not pool:
            continue
        if len(pool) > 1 and pool[1][0] < pool[0][0] * 1.3 + 2:
            issues.append("LABEL_PLACEMENT_AMBIGUOUS")
            continue
        slot = pool[0][1]
        if name:
            sym = name.group(1) + (f"_{name.group(2)}" if name.group(2) else "")
            if slot in names and names[slot] != sym or sym in names.values() and names.get(slot) != sym:
                issues.append("LABEL_PLACEMENT_AMBIGUOUS")
            names[slot] = sym
        if val:
            values[slot] = float(val.group(1))
    return names, values


def _scene(problem_id: str, c: Circuit, t: Trace, shape: Tuple[int, int]) -> MSEGScene:
    H, W = shape
    nodes = []
    for i, n in enumerate(c.nodes):
        b = t.net_boxes[0] if not t.net_boxes else t.net_boxes[min(n, len(t.net_boxes) - 1)] if n >= 0 else (0, 0, H, W)
        nodes.append(SceneNode(id=f"N{n}", kind="junction", label=chr(65 + i), x_norm=min(1, (b[1] + b[3]) / 2 / W), y_norm=min(1, (b[0] + b[2]) / 2 / H)))
    edges = [SceneEdge(id=f"E{i + 1}", kind=k.kind, u=f"N{k.u}", v=f"N{k.v}", symbol=None if k.name.startswith("?") else k.name, numeric_value=k.value,  # type: ignore[arg-type]
                       unit="ohm" if k.kind == "resistor" else "V") for i, k in enumerate(c.components)]
    return MSEGScene(problem_id=problem_id, domain="dc_circuit", nodes=nodes, edges=edges)


def scene_to_circuit(scene: MSEGScene) -> Optional[Circuit]:
    """Graph of a proposed scene, with plain wires contracted. None when components are unnamed or duplicated."""
    ids = {n.id: i for i, n in enumerate(scene.nodes)}
    for e in scene.edges:
        ids.setdefault(e.u, len(ids))
        ids.setdefault(e.v, len(ids))
    parent = {i: i for i in ids.values()}

    def find(a: int) -> int:
        while parent[a] != a:
            a = parent[a]
        return a

    for e in scene.edges:
        if e.kind == "wire":
            parent[find(ids[e.u])] = find(ids[e.v])
    comps = [Component(e.symbol or "", e.kind, find(ids[e.u]), find(ids[e.v]), e.numeric_value) for e in scene.edges if e.kind in ("resistor", "battery")]
    names = [c.name for c in comps]
    return None if not comps or "" in names or len(set(names)) != len(names) else Circuit(comps)


def _finish(scene: MSEGScene, issues: List[str]) -> VerificationTier:
    issues = list(dict.fromkeys(issues))
    scene.discordance_reasons = issues
    hard = any(i.split(":")[0] in HARD for i in issues)
    scene.verification_tier = VerificationTier.TIER_3_ABSTAINED if hard else VerificationTier.TIER_2_DISCLOSED_AMBIGUITY if issues else VerificationTier.TIER_1_VERIFIED
    return scene.verification_tier


def compile_diagram(problem_id: str, domain: str, prose: ProseGivens, gray: Optional[np.ndarray] = None, svg: Optional[str] = None,
                    proposal: Optional[MSEGScene] = None) -> DiagramResult:
    """Compile one circuit or triangle image."""
    texts: List[Tuple[float, float, str]] = []
    if svg is not None:
        gray, texts = render_svg(svg)
    if gray is None:
        raise ImageError("No image was supplied.", "BAD_IMAGE")
    b = binarise(gray)
    issues: List[str] = []
    if b.contrast < 0.25:
        issues.append("LOW_CONTRAST")
    if b.ambiguity > 0.9:
        issues.append("BLURRED")
    evidence: Dict[str, object] = {"contrast": round(b.contrast, 3), "ink_ambiguity": round(b.ambiguity, 3), "inverted": b.inverted, "source": "svg" if svg is not None else "raster"}
    if issues:
        scene = MSEGScene(problem_id=problem_id, domain=domain, evidence=evidence)  # type: ignore[arg-type]
        _finish(scene, issues)
        return DiagramResult(scene)
    return _triangle(problem_id, prose, b.mask, texts, proposal, evidence) if domain == "planar_geometry" else _dc(problem_id, prose, b.mask, texts, proposal, evidence)


def _dc(pid: str, prose: ProseGivens, mask: np.ndarray, texts, proposal: Optional[MSEGScene], evidence: Dict[str, object]) -> DiagramResult:
    t = trace_circuit(mask)
    issues = list(t.issues)
    if not t.resistors or "OPEN_TERMINAL" in issues:
        scene = MSEGScene(problem_id=pid, domain="dc_circuit", evidence=evidence)
        _finish(scene, issues or ["NO_COMPONENTS_FOUND"])
        return DiagramResult(scene)
    c = _circuit(t)
    evidence.update(resistors=len(t.resistors), batteries=len(t.batteries), nodes=len(c.nodes), edges=len(c.components), connected_parts=c.connected_parts(),
                    cycle_rank=c.cycle_rank, unmarked_crossings=len(t.crossings), stroke_width=t.width)
    if not t.batteries:
        issues.append("NO_BATTERY_FOUND")
    if c.connected_parts() != 1:
        issues.append("DISCONNECTED")
    if t.crossings:
        issues.append("CROSSING_WITHOUT_DOT")
    elif not issues and reduce_network(c) is None:
        issues.append("NOT_SERIES_PARALLEL")

    vals = {k: v for k, v in prose.symbols.items() if re.fullmatch(r"[RV](_\w+)?", k)}
    r_names = sorted(k for k in vals if k.startswith("R"))
    if any(v <= 0 for v in vals.values()):
        issues.append("NON_POSITIVE_COMPONENT")
    names, label_vals = _attach_labels(t, texts, issues)

    def resolve(circ: Circuit, log: List[str]) -> Circuit:
        slots = [x.name for x in circ.components if x.kind == "resistor"]
        if names and all(s in names for s in slots):  # drawing carries its own labels
            out = circ.relabel(names)
            evidence["labels_from"] = "drawing"
            if r_names and set(r_names) != {names[s] for s in slots}:
                log.append("LABELS_DISAGREE_WITH_TEXT")
            psets = parallel_sets(reduce_network(out))
            if any(frozenset(g) not in psets for g in prose.parallel_groups) or any(set(prose.series_symbols) & p for p in psets):
                log.append("PROSE_STRUCTURE_DISAGREES_WITH_DRAWING")
        else:
            opts = labelings(circ, r_names, prose.parallel_groups, prose.series_symbols)
            if len(r_names) != len(slots):
                log.append(f"COMPONENT_COUNT_MISMATCH:text={len(r_names)}:image={len(slots)}")
                return circ
            if not opts:
                log.append("PROSE_STRUCTURE_DISAGREES_WITH_DRAWING")
                return circ
            if len(opts) > 1:
                log.append(f"LABEL_PLACEMENT_NOT_DETERMINED:{len(opts)}")
                return circ
            out = opts[0]
            evidence["labels_from"] = "text"
        final = []
        for old, new in zip(circ.components, out.components):
            v = vals.get(new.name)
            lv = label_vals.get(old.name)
            if v is not None and lv is not None and abs(v - lv) > 1e-9:
                log.append(f"VALUE_MISMATCH:{new.name}")
            v = v if v is not None else lv
            if v is None:
                log.append(f"VALUE_NOT_STATED:{new.name}")
            final.append(replace(new, value=v))
        return Circuit(final)

    out = resolve(c, issues)
    alternatives: List[Dict[str, object]] = []
    if t.crossings and t.split:
        for tag, tr in (("crossing_wires_joined", t), ("crossing_wires_separate", t.split)):
            if set(tr.issues) & HARD:
                continue
            cc = resolve(_circuit(tr), [])
            alternatives.append({"tag": tag, "equations": circuit_equations(cc)[0] if not any(x.name.startswith("?") for x in cc.components) else []})
    if proposal is not None:
        pc = scene_to_circuit(proposal)
        evidence["ai_proposal"] = "agrees" if pc and pc.signature() == out.signature() and all(
            q.value is None or p.value is None or abs(q.value - p.value) < 1e-9 for q in pc.components for p in out.components if p.name == q.name) else "disagrees"
        if evidence["ai_proposal"] == "disagrees":
            issues.append("AI_PROPOSAL_DISAGREES")  # an AI reading can lower the tier, never raise it
    scene = _scene(pid, out, t, mask.shape)  # type: ignore[arg-type]
    scene.evidence = evidence
    scene.readings = [str(a["tag"]) for a in alternatives]
    tier = _finish(scene, issues)
    eqs, new = ([], [])
    if tier != VerificationTier.TIER_3_ABSTAINED and not any(x.name.startswith("?") for x in out.components) and not t.crossings:
        eqs, new = circuit_equations(out)
    scene.derived_equations = eqs
    return DiagramResult(scene, out, eqs, new, alternatives)


def _triangle(pid: str, prose: ProseGivens, mask: np.ndarray, texts, proposal: Optional[MSEGScene], evidence: Dict[str, object]) -> DiagramResult:
    tri, issues = find_triangle(mask)
    if tri is None:
        scene = MSEGScene(problem_id=pid, domain="planar_geometry", evidence=evidence)
        _finish(scene, issues)
        return DiagramResult(scene)
    H, W = mask.shape
    angles = {k: v for k, v in prose.symbols.items() if k.startswith("angle_")}
    if any(v <= 0 for v in angles.values()) or sum(angles.values()) >= 180 and len(angles) < 3 or len(angles) == 3 and abs(sum(angles.values()) - 180) > 1e-6:
        issues.append("ANGLE_SUM_INVARIANT_VIOLATION")
    letters = sorted({k.split("_")[1] for k in angles} | {x for m in re.findall(r"(?:triangle|त्रिभुज|முக்கோணம்|△|∆)\s*([A-Z]{3})", prose.source_text) for x in m})
    placed: Dict[int, str] = {}
    for x, y, s in texts:
        m = re.match(r"([A-Z])\b", s)
        if m:
            d = sorted((np.hypot(px - x, py - y), i) for i, (px, py) in enumerate(tri))
            if d[1][0] < d[0][0] * 1.3 or d[0][1] in placed:
                issues.append("LABEL_PLACEMENT_AMBIGUOUS")
            else:
                placed[d[0][1]] = m.group(1)
    if len(placed) == 3:
        if letters and not set(letters) <= set(placed.values()):
            issues.append("LABELS_DISAGREE_WITH_TEXT")
        names = [placed[i] for i in range(3)]
        evidence["labels_from"] = "drawing"
    else:  # every vertex of a triangle is equivalent, so letter positions do not change the relations used here
        names = (letters + [x for x in "ABC" if x not in letters])[:3]
        evidence["labels_from"] = "text"
    drawn = drawn_angles(tri)
    evidence.update(vertices=3, sides=3, cycle_rank=1, drawn_angles=[round(a, 1) for a in drawn], figure_to_scale=None)
    if len(placed) == 3 and angles:
        evidence["figure_to_scale"] = all(abs(drawn[i] - angles[f"angle_{n}"]) < 6 for i, n in enumerate(names) if f"angle_{n}" in angles)
    sides = {}
    for i in range(3):
        a, b_ = sorted((names[i], names[(i + 1) % 3]))
        v = prose.symbols.get(a + b_, prose.symbols.get(b_ + a))
        sides[a + b_] = (a, b_, v)
    known = sorted(v for _, _, v in sides.values() if v is not None)
    if any(v <= 0 for v in known) or len(known) == 3 and known[0] + known[1] <= known[2]:
        issues.append("TRIANGLE_INEQUALITY_VIOLATION")
    if proposal is not None:
        ok = len(proposal.nodes) == 3 and len({frozenset((e.u, e.v)) for e in proposal.edges if e.kind == "segment"}) == 3
        evidence["ai_proposal"] = "agrees" if ok else "disagrees"
        if not ok:
            issues.append("AI_PROPOSAL_DISAGREES")
    scene = MSEGScene(problem_id=pid, domain="planar_geometry", evidence=evidence,
                      nodes=[SceneNode(id=n, kind="vertex", label=n, x_norm=min(1, tri[i][0] / W), y_norm=min(1, tri[i][1] / H)) for i, n in enumerate(names)],
                      edges=[SceneEdge(id=k, kind="segment", u=a, v=b_, symbol=k, numeric_value=v) for k, (a, b_, v) in sides.items()])
    tier = _finish(scene, issues)
    eqs = [] if tier == VerificationTier.TIER_3_ABSTAINED else [" + ".join(f"angle_{n}" for n in sorted(names)) + " = 180"]
    scene.derived_equations = eqs
    return DiagramResult(scene, None, eqs, [f"angle_{n}" for n in names])

