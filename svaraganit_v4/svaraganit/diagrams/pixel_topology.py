"""Pixel evidence: connected components, stroke width, resistor boxes, battery plates, junctions, crossings and wire nets.

Drawing conventions accepted: horizontal/vertical wires, hollow rectangular resistors, two-plate cells, filled dots for joins.
Anything else is reported as an issue instead of being guessed.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional, Tuple

import numpy as np

Box = Tuple[int, int, int, int]  # y0, x0, y1, x1 (exclusive)


def label(mask: np.ndarray, eight: bool = True) -> Tuple[np.ndarray, int]:
    """Connected-component labels (1..n) by run-length union-find."""
    h, w = mask.shape
    out = np.zeros((h, w), dtype=np.int32)
    parent = [0]

    def find(a: int) -> int:
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    prev: List[Tuple[int, int, int]] = []
    reach = 1 if eight else 0
    d = np.diff(np.pad(mask.astype(np.int8), ((0, 0), (1, 1))), axis=1)
    for y in range(h):
        starts, ends = np.flatnonzero(d[y] == 1), np.flatnonzero(d[y] == -1)
        cur: List[Tuple[int, int, int]] = []
        j = 0
        for s, e in zip(starts.tolist(), ends.tolist()):
            lab = 0
            while j < len(prev) and prev[j][1] + reach <= s:
                j += 1
            k = j
            while k < len(prev) and prev[k][0] < e + reach:
                r = find(prev[k][2])
                if lab:
                    parent[max(lab, r)] = min(lab, r)
                    lab = min(lab, r)
                else:
                    lab = r
                k += 1
            if not lab:
                lab = len(parent)
                parent.append(lab)
            out[y, s:e] = lab
            cur.append((s, e, lab))
        prev = cur
    remap = np.zeros(len(parent), dtype=np.int32)
    n = 0
    for i in range(1, len(parent)):
        r = find(i)
        if r == i:
            n += 1
            remap[i] = n
    for i in range(1, len(parent)):
        remap[i] = remap[find(i)]
    return remap[out], n


def boxes(lab: np.ndarray, n: int) -> List[Box]:
    ys, xs = np.nonzero(lab)
    v = lab[ys, xs]
    y0, x0 = np.full(n + 1, 1 << 30), np.full(n + 1, 1 << 30)
    y1, x1 = np.zeros(n + 1, dtype=int), np.zeros(n + 1, dtype=int)
    np.minimum.at(y0, v, ys), np.minimum.at(x0, v, xs)
    np.maximum.at(y1, v, ys + 1), np.maximum.at(x1, v, xs + 1)
    return [(int(y0[i]), int(x0[i]), int(y1[i]), int(x1[i])) for i in range(1, n + 1)]


def run_lengths(mask: np.ndarray) -> np.ndarray:
    """Length of the horizontal run that contains each ink pixel."""
    h, w = mask.shape
    flat = np.pad(mask, ((0, 0), (0, 1))).ravel()
    d = np.diff(np.concatenate([[0], flat.astype(np.int8), [0]]))
    s, e = np.flatnonzero(d == 1), np.flatnonzero(d == -1)
    out = np.zeros(flat.size + 1, dtype=np.int64)
    np.add.at(out, s, e - s)
    np.add.at(out, e, s - e)
    return np.cumsum(out)[:-1].reshape(h, w + 1)[:, :w]


def dilate(mask: np.ndarray, r: int) -> np.ndarray:
    return _window(mask, r) > 0


def _window(mask: np.ndarray, r: int) -> np.ndarray:
    k = 2 * r + 1
    p = np.pad(mask.astype(np.int64), r + 1)
    s = p.cumsum(0).cumsum(1)
    return (s[k:, k:] - s[:-k, k:] - s[k:, :-k] + s[:-k, :-k])[: mask.shape[0], : mask.shape[1]]


@dataclass
class Resistor:
    box: Box
    horizontal: bool
    ends: List[int] = field(default_factory=list)

    @property
    def centre(self) -> Tuple[float, float]:
        return (self.box[0] + self.box[2]) / 2, (self.box[1] + self.box[3]) / 2


@dataclass
class Battery(Resistor):
    pass


@dataclass
class Trace:
    width: int = 0
    resistors: List[Resistor] = field(default_factory=list)
    batteries: List[Battery] = field(default_factory=list)
    nets: int = 0
    net_boxes: List[Box] = field(default_factory=list)
    crossings: List[Tuple[int, int]] = field(default_factory=list)
    split: Optional["Trace"] = None  # the reading in which unmarked crossings do not touch
    issues: List[str] = field(default_factory=list)


def stroke_width(mask: np.ndarray) -> int:
    t = np.minimum(run_lengths(mask), run_lengths(mask.T).T)[mask]
    return max(1, int(np.median(t))) if t.size else 0


def holes(mask: np.ndarray) -> Tuple[np.ndarray, List[Tuple[int, Box, int]]]:
    """4-connected background regions that do not reach the image border: (label image, [(id, box, area)])."""
    lab, n = label(~np.pad(mask, 1), eight=False)
    lab = lab[1:-1, 1:-1]
    outer = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])).tolist())
    # the padded frame joins everything that touches the border, so its label is the only outer one
    area = np.bincount(lab.ravel(), minlength=n + 1)
    bx = boxes(lab, n) if n else []
    return lab, [(i, bx[i - 1], int(area[i])) for i in range(1, n + 1) if i not in outer and area[i] > 0]


def _runs_1d(v: np.ndarray) -> List[Tuple[int, int]]:
    d = np.diff(np.concatenate([[0], v.astype(np.int8), [0]]))
    return list(zip(np.flatnonzero(d == 1).tolist(), np.flatnonzero(d == -1).tolist()))


def _find_resistors(mask: np.ndarray, w: int) -> List[Resistor]:
    H, W = mask.shape
    found = []
    for _, (y0, x0, y1, x1), area in holes(mask)[1]:
        bh, bw = y1 - y0, x1 - x0
        if min(bh, bw) < max(3, w) or area < 0.9 * bh * bw or max(bh, bw) < 1.4 * min(bh, bw):
            continue
        # walk outwards through the outline, then look for strokes leaving the box
        off = w + max(2, w // 2 + 1)
        a, b, c, d = y0 - off, x0 - off, y1 + off, x1 + off
        if a < 0 or b < 0 or c > H or d > W:
            continue
        side = {"t": mask[a, b:d], "b": mask[c - 1, b:d], "l": mask[a:c, b], "r": mask[a:c, d - 1]}
        arms = {k: _runs_1d(v) for k, v in side.items()}
        horiz = bw > bh
        ends, flanks = (("l", "r"), ("t", "b")) if horiz else (("t", "b"), ("l", "r"))
        if any(arms[k] for k in flanks) or any(len(arms[k]) != 1 for k in ends):
            continue
        mid = (c - a) / 2 if horiz else (d - b) / 2
        if any(abs((arms[k][0][0] + arms[k][0][1]) / 2 - mid) > max(2, 0.25 * min(bh, bw)) or arms[k][0][1] - arms[k][0][0] > 2.5 * w + 1 for k in ends):
            continue
        found.append(Resistor((y0 - w, x0 - w, y1 + w, x1 + w), horiz))
    return found


def _segments(mask: np.ndarray, w: int, min_len: int) -> List[Box]:
    """Horizontal straight strokes: pixels in long horizontal runs, grouped."""
    long = mask & (run_lengths(mask) >= min_len)
    lab, n = label(long)
    return [b for b in boxes(lab, n)] if n else []


def _find_batteries(mask: np.ndarray, w: int) -> List[Battery]:
    """Two parallel plates with a gap, each fed at its middle by a wire from the outer side."""
    out: List[Battery] = []
    for flip in (False, True):
        m = mask.T if flip else mask
        H, W = m.shape
        # plates are vertical here, so wires arrive horizontally
        plates = []
        for x0, y0, x1, y1 in _segments(m.T, w, max(4, 3 * w)):
            length, thick = y1 - y0, x1 - x0
            if thick > 3 * w + 2 or length < 2 * thick:
                continue
            # free ends: nothing continues beyond or sideways at the tips
            pad = w + 1
            tips = [(max(0, y0 - pad), y0), (y1, min(H, y1 + pad))]
            if any(m[a:b, max(0, x0 - pad): x1 + pad].any() for a, b in tips):
                continue
            left = _runs_1d(m[y0:y1, max(0, x0 - pad)])
            right = _runs_1d(m[y0:y1, min(W - 1, x1 + pad - 1)])
            arms = [("l", r) for r in left] + [("r", r) for r in right]
            if len(arms) != 1:
                continue
            side, (s, e) = arms[0]
            if abs((s + e) / 2 - length / 2) > max(2, 0.2 * length) or e - s > 2.5 * w + 1:
                continue
            plates.append((x0, x1, y0, y1, side, y0 + (s + e) / 2))
        for p in plates:
            if p[4] != "l":
                continue
            for q in plates:
                gap = q[0] - p[1]
                if q[4] == "r" and w <= gap <= max(8 * w, 14) and abs(p[5] - q[5]) <= max(2, w):
                    lp, lq = p[3] - p[2], q[3] - q[2]
                    if m[int((p[5] + q[5]) / 2), p[1] + 1 : q[0] - 1].any() or max(lp, lq) < 1.25 * min(lp, lq):
                        continue
                    b = (min(p[2], q[2]), p[0], max(p[3], q[3]), q[1])
                    out.append(Battery((b[1], b[0], b[3], b[2]) if flip else b, not flip))
    return out


def _terminals(c: Resistor, w: int) -> List[Tuple[int, int]]:
    y0, x0, y1, x1 = c.box
    cy, cx = int(round((y0 + y1 - 1) / 2)), int(round((x0 + x1 - 1) / 2))
    g = w + 1
    return [(cy, x0 - g), (cy, x1 - 1 + g)] if c.horizontal else [(y0 - g, cx), (y1 - 1 + g, cx)]


def trace_circuit(mask: np.ndarray, split_crossings: bool = False) -> Trace:
    """Recover components and electrical nets from an ink mask."""
    w = stroke_width(mask)
    t = Trace(width=w)
    if not w:
        t.issues.append("NO_INK")
        return t
    t.resistors, t.batteries = _find_resistors(mask, w), _find_batteries(mask, w)
    comps: List[Resistor] = [*t.resistors, *t.batteries]
    if not comps:
        t.issues.append("NO_COMPONENTS_FOUND")
        return t
    wires = mask.copy()
    for c in comps:
        y0, x0, y1, x1 = c.box
        wires[max(0, y0 - 1): y1 + 1, max(0, x0 - 1): x1 + 1] = False

    dots = _window(wires, max(1, int(round(0.9 * w)))) == (2 * max(1, int(round(0.9 * w))) + 1) ** 2
    dots = dilate(dots, max(1, int(round(0.9 * w))) + 1)
    L = 4 * w + 1
    hseg, vseg = wires & (run_lengths(wires) >= L), wires & (run_lengths(wires.T).T >= L)
    lab_x, nx = label(hseg & vseg)
    H, W = wires.shape
    joins: List[Tuple[int, int, int]] = []
    for y0, x0, y1, x1 in (boxes(lab_x, nx) if nx else []):
        cy, cx, r = (y0 + y1) // 2, (x0 + x1) // 2, 2 * w + 2
        arms = [cy - r >= 0 and vseg[cy - r, x0:x1].any(), cy + r < H and vseg[cy + r, x0:x1].any(), cx - r >= 0 and hseg[y0:y1, cx - r].any(), cx + r < W and hseg[y0:y1, cx + r].any()]
        if all(arms) and not dots[cy, cx]:
            t.crossings.append((cy, cx))
            joins.append((cy, cx, w))
    unions: List[Tuple[Tuple[int, int], Tuple[int, int]]] = []
    if split_crossings:
        for cy, cx, _ in joins:
            r = w // 2 + 2
            wires[cy - r: cy + r + 1, cx - r: cx + r + 1] = False
            unions += [((cy - r - 1, cx), (cy + r + 1, cx)), ((cy, cx - r - 1), (cy, cx + r + 1))]
    lab, n = label(wires)
    parent = list(range(n + 1))

    def find(a: int) -> int:
        while parent[a] != a:
            a = parent[a]
        return a

    def at(y: int, x: int) -> int:
        patch = lab[max(0, y - 1): y + 2, max(0, x - 1): x + 2]
        v = patch[patch > 0]
        return int(np.bincount(v).argmax()) if v.size else 0

    for p, q in unions:
        a, b = at(*p), at(*q)
        if a and b:
            parent[find(a)] = find(b)
    used: dict[int, int] = {}
    for c in comps:
        for ty, tx in _terminals(c, w):
            k = at(ty, tx) if 0 <= ty < H and 0 <= tx < W else 0
            if not k:
                t.issues.append("OPEN_TERMINAL")
                c.ends.append(-1)
            else:
                c.ends.append(used.setdefault(find(k), len(used)))
    t.nets = len(used)
    keep = np.isin(lab, [i for i in range(1, n + 1) if find(i) in used])
    nb = boxes(lab, n)
    t.net_boxes = [b for i, b in enumerate(nb, 1) if find(i) in used]

    # every loop must contain a component, so a closed loop of bare wire means a short or a symbol we do not know
    if holes(keep)[1]:
        t.issues.append("UNRECOGNISED_SYMBOL_OR_SHORT")
    stray = keep & ~(hseg | vseg) & ~dilate(hseg | vseg, w // 2 + 1) & ~dots
    # ignore the short stubs left where a component was cut out
    near = np.zeros_like(keep)
    for c in comps:
        y0, x0, y1, x1 = c.box
        near[max(0, y0 - L): y1 + L, max(0, x0 - L): x1 + L] = True
    if (stray & ~near).sum() > 6 * w * w:
        t.issues.append("UNSUPPORTED_STROKES")
    # large ink that belongs to no net or component (labels are small)
    scale = max(max(c.box[2] - c.box[0], c.box[3] - c.box[1]) for c in comps)
    for i, (y0, x0, y1, x1) in enumerate(nb, 1):
        if find(i) not in used and max(y1 - y0, x1 - x0) > 1.2 * scale:
            t.issues.append("UNEXPLAINED_STROKES")
            break
    if t.crossings and not split_crossings:
        t.split = trace_circuit(mask, True)
    t.issues = list(dict.fromkeys(t.issues))
    return t
