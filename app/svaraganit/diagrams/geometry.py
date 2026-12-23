"""Triangle recognition from a single closed outline."""

from __future__ import annotations

import math
from typing import List, Optional, Tuple

import numpy as np

from .pixel_topology import holes, stroke_width

Point = Tuple[float, float]  # x, y


def _hull(pts: List[Point]) -> List[Point]:
    pts = sorted(set(pts))

    def half(seq: List[Point]) -> List[Point]:
        out: List[Point] = []
        for p in seq:
            while len(out) >= 2 and (out[-1][0] - out[-2][0]) * (p[1] - out[-2][1]) - (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0]) <= 0:
                out.pop()
            out.append(p)
        return out[:-1]

    return half(pts) + half(pts[::-1])


def _area(a: Point, b: Point, c: Point) -> float:
    return abs((b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])) / 2


def find_triangle(mask: np.ndarray) -> Tuple[Optional[List[Point]], List[str]]:
    """Vertices of the drawn triangle, or the reason it is not one. Extra enclosed regions (medians, altitudes) cause abstention."""
    w = stroke_width(mask)
    if not w:
        return None, ["NO_INK"]
    lab, hs = holes(mask)
    if not hs:
        return None, ["OUTLINE_NOT_CLOSED"]
    big = max(hs, key=lambda h: h[2])
    if big[2] < 0.01 * mask.size:
        return None, ["OUTLINE_NOT_CLOSED"]
    if any(h[2] > 0.06 * big[2] for h in hs if h[0] != big[0]):
        return None, ["EXTRA_LINES_IN_FIGURE"]
    region = lab == big[0]
    pts: List[Point] = []
    for y in np.flatnonzero(region.any(1)).tolist():
        xs = np.flatnonzero(region[y])
        pts += [(float(xs[0]), float(y)), (float(xs[-1] + 1), float(y)), (float(xs[0]), float(y + 1)), (float(xs[-1] + 1), float(y + 1))]
    hull = _hull(pts)
    if len(hull) < 3:
        return None, ["NOT_A_TRIANGLE"]
    if len(hull) > 60:
        hull = hull[:: math.ceil(len(hull) / 60)]
    n = len(hull)
    tri = max(((hull[i], hull[j], hull[k]) for i in range(n) for j in range(i + 1, n) for k in range(j + 1, n)), key=lambda t: _area(*t))
    inscribed = _area(*tri)
    if inscribed <= 0 or big[2] / inscribed > 1.12 or big[2] / inscribed < 0.85:
        return None, ["NOT_A_TRIANGLE"]
    return list(tri), []


def drawn_angles(tri: List[Point]) -> List[float]:
    out = []
    for i in range(3):
        a, b, c = tri[i], tri[(i + 1) % 3], tri[(i + 2) % 3]
        v, w = (b[0] - a[0], b[1] - a[1]), (c[0] - a[0], c[1] - a[1])
        cos = (v[0] * w[0] + v[1] * w[1]) / (math.hypot(*v) * math.hypot(*w))
        out.append(math.degrees(math.acos(max(-1.0, min(1.0, cos)))))
    return out
