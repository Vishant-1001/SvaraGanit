"""Static SVG import. Geometry is rasterised locally and goes through the same pixel checks; <text> gives real labels."""

from __future__ import annotations

import math
import re
import xml.etree.ElementTree as ET
from typing import List, Tuple

import numpy as np
from PIL import Image, ImageDraw

from .preprocessing import ImageError

MAX_SVG, MAX_ELEMENTS, TARGET = 200_000, 2000, 800
_NUM = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")
_IGNORED = {"title", "desc", "metadata", "defs", "style"}
Matrix = Tuple[float, float, float, float, float, float]
Text = Tuple[float, float, str]


def _mul(m: Matrix, n: Matrix) -> Matrix:
    a, b, c, d, e, f = m
    g, h, i, j, k, l_ = n
    return (a * g + c * h, b * g + d * h, a * i + c * j, b * i + d * j, a * k + c * l_ + e, b * k + d * l_ + f)


def _transform(s: str) -> Matrix:
    m: Matrix = (1, 0, 0, 1, 0, 0)
    for name, args in re.findall(r"(\w+)\s*\(([^)]*)\)", s or ""):
        v = [float(x) for x in _NUM.findall(args)]
        if name == "translate" and v:
            t: Matrix = (1, 0, 0, 1, v[0], v[1] if len(v) > 1 else 0)
        elif name == "scale" and v:
            t = (v[0], 0, 0, v[1] if len(v) > 1 else v[0], 0, 0)
        elif name == "matrix" and len(v) == 6:
            t = tuple(v)  # type: ignore[assignment]
        elif name == "rotate" and len(v) == 1:
            r = math.radians(v[0])
            t = (math.cos(r), math.sin(r), -math.sin(r), math.cos(r), 0, 0)
        else:
            raise ImageError(f"SVG transform {name!r} is not supported.", "UNSUPPORTED_SVG")
        m = _mul(m, t)
    return m


def _path(d: str) -> List[List[Tuple[float, float]]]:
    toks = re.findall(r"[A-Za-z]|" + _NUM.pattern, d)
    subs: List[List[Tuple[float, float]]] = []
    x = y = 0.0
    cmd = ""
    i = 0
    while i < len(toks):
        if toks[i].isalpha():
            cmd = toks[i]
            i += 1
            if cmd in "Zz":
                if subs:
                    subs[-1].append(subs[-1][0])
                    x, y = subs[-1][0]
                continue
        need = {"M": 2, "L": 2, "H": 1, "V": 1}.get(cmd.upper())
        if need is None:
            raise ImageError("Curved SVG paths are not supported.", "UNSUPPORTED_SVG")
        v = [float(t) for t in toks[i : i + need]]
        if len(v) < need:
            raise ImageError("The SVG path is malformed.", "BAD_IMAGE")
        i += need
        rel = cmd.islower()
        if cmd.upper() == "H":
            x = x + v[0] if rel else v[0]
        elif cmd.upper() == "V":
            y = y + v[0] if rel else v[0]
        else:
            x, y = (x + v[0], y + v[1]) if rel else (v[0], v[1])
        if cmd.upper() == "M":
            subs.append([(x, y)])
            cmd = "l" if rel else "L"
        elif not subs:
            raise ImageError("The SVG path is malformed.", "BAD_IMAGE")
        else:
            subs[-1].append((x, y))
    return subs


def render_svg(svg: str) -> Tuple[np.ndarray, List[Text]]:
    """Return (greyscale image, text labels in pixel coordinates). Never executes or fetches anything."""
    if len(svg) > MAX_SVG:
        raise ImageError("The SVG is too large.", "TOO_LARGE")
    if re.search(r"<!DOCTYPE|<!ENTITY", svg, re.I):
        raise ImageError("SVG files with DOCTYPE or ENTITY declarations are refused.", "UNSAFE_SVG")
    try:
        root = ET.fromstring(svg)
    except ET.ParseError as exc:
        raise ImageError("This is not valid SVG.", "BAD_IMAGE") from exc
    if root.tag.split("}")[-1] != "svg":
        raise ImageError("This is not an SVG document.", "BAD_IMAGE")
    lines: List[Tuple[List[Tuple[float, float]], float, bool, bool]] = []
    texts: List[Text] = []
    count = 0

    def f(el: ET.Element, k: str, default: float = 0.0) -> float:
        m = _NUM.match((el.get(k) or "").strip())
        return float(m.group()) if m else default

    def walk(el: ET.Element, m: Matrix, inherit: dict) -> None:
        nonlocal count
        count += 1
        if count > MAX_ELEMENTS:
            raise ImageError("The SVG has too many elements.", "TOO_LARGE")
        tag = el.tag.split("}")[-1] if isinstance(el.tag, str) else "comment"
        if tag in _IGNORED or tag == "comment":
            return
        m = _mul(m, _transform(el.get("transform") or ""))
        st = dict(inherit)
        for k in ("stroke", "fill", "stroke-width", "display", "visibility"):
            if el.get(k):
                st[k] = el.get(k)
        for part in (el.get("style") or "").split(";"):
            if ":" in part:
                k, v = part.split(":", 1)
                st[k.strip()] = v.strip()
        if st.get("display") == "none" or st.get("visibility") == "hidden":
            return
        sc = math.sqrt(abs(m[0] * m[3] - m[1] * m[2]))
        sw = float((_NUM.findall(str(st.get("stroke-width", "1"))) or ["1"])[0]) * sc
        filled = st.get("fill", "black") not in ("none", "transparent", "white", "#fff", "#ffffff")
        stroked = st.get("stroke", "none") not in ("none", "transparent", "white", "#fff", "#ffffff")

        def add(pts: List[Tuple[float, float]], closed: bool) -> None:
            q = [(m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5]) for x, y in pts]
            if stroked or (filled and closed):
                lines.append((q, sw if stroked else 0.0, closed, filled and closed))

        if tag in ("svg", "g", "a"):
            for c in el:
                walk(c, m, st)
        elif tag == "line":
            add([(f(el, "x1"), f(el, "y1")), (f(el, "x2"), f(el, "y2"))], False)
        elif tag in ("polyline", "polygon"):
            v = [float(x) for x in _NUM.findall(el.get("points") or "")]
            pts = list(zip(v[::2], v[1::2]))
            if len(pts) >= 2:
                add(pts + ([pts[0]] if tag == "polygon" else []), tag == "polygon")
        elif tag == "rect":
            x, y, w, h = f(el, "x"), f(el, "y"), f(el, "width"), f(el, "height")
            add([(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)], True)
        elif tag in ("circle", "ellipse"):
            rx, ry = (f(el, "r"),) * 2 if tag == "circle" else (f(el, "rx"), f(el, "ry"))
            add([(f(el, "cx") + rx * math.cos(t * math.pi / 24), f(el, "cy") + ry * math.sin(t * math.pi / 24)) for t in range(49)], True)
        elif tag == "path":
            for sub in _path(el.get("d") or ""):
                add(sub, len(sub) > 2 and sub[0] == sub[-1])
        elif tag == "text":
            s = " ".join("".join(el.itertext()).split())
            x, y = f(el, "x"), f(el, "y") - f(el, "font-size", 14) * 0.35
            if s:
                texts.append((m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5], s[:60]))
        else:
            raise ImageError(f"SVG element <{tag}> is not supported, so the drawing cannot be read completely.", "UNSUPPORTED_SVG")

    walk(root, (1, 0, 0, 1, 0, 0), {})
    if not lines:
        raise ImageError("The SVG contains no drawing.", "BAD_IMAGE")
    xs, ys = [x for q, *_ in lines for x, _ in q], [y for q, *_ in lines for _, y in q]
    if not all(math.isfinite(v) and abs(v) < 1e6 for v in xs + ys):
        raise ImageError("The SVG coordinates are out of range.", "BAD_IMAGE")
    span = max(max(xs) - min(xs), max(ys) - min(ys), 1e-6)
    s = TARGET / span
    pad = 40
    ox, oy = min(xs) * s - pad, min(ys) * s - pad
    im = Image.new("L", (int((max(xs) - min(xs)) * s) + 2 * pad, int((max(ys) - min(ys)) * s) + 2 * pad), 255)
    d = ImageDraw.Draw(im)
    for q, sw, _, fill in lines:
        p = [(round(x * s - ox), round(y * s - oy)) for x, y in q]
        if fill:
            d.polygon(p, fill=0)
        if sw:
            w = max(3, min(12, round(sw * s)))
            d.line(p, fill=0, width=w, joint="curve")
            r = (w - 1) / 2
            for x, y in p:  # square caps close corners
                d.rectangle((x - r, y - r, x + r, y + r), fill=0)
    return np.asarray(im, dtype=np.float64) / 255.0, [(x * s - ox, y * s - oy, t) for x, y, t in texts]
