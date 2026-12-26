"""Prose givens, equation candidates and pixel cycle-rank evidence. Diagram graphs are built in `diagrams/`, tables in `tables.py`."""

from __future__ import annotations

from collections import deque
import re
from typing import Dict, List, Optional, Sequence, Tuple
import numpy as np

from .lexicon import clean_text
from .models import PixelTopologySummary, ProseGivens
from .tables import compile_data_table, verbalize_table_cell  # noqa: F401  (public v4/v5 import path)


def _count_connected_components(mask: np.ndarray, eight_connected: bool = True) -> int:
    """Count connected components of True pixels in a 2D boolean mask using deterministic BFS."""
    h, w = mask.shape
    visited = np.zeros((h, w), dtype=bool)
    neighbors = (
        [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
        if eight_connected
        else [(-1, 0), (1, 0), (0, -1), (0, 1)]
    )
    count = 0
    ys, xs = np.where(mask)
    for sy, sx in zip(ys.tolist(), xs.tolist()):
        if not visited[sy, sx]:
            count += 1
            visited[sy, sx] = True
            q = deque([(sy, sx)])
            while q:
                cy, cx = q.popleft()
                for dy, dx in neighbors:
                    ny, nx = cy + dy, cx + dx
                    if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not visited[ny, nx]:
                        visited[ny, nx] = True
                        q.append((ny, nx))
    return count


def analyze_raster_topology_numpy(
    image_grid: Sequence[Sequence[float]] | np.ndarray,
    foreground_threshold: float = 0.5,
) -> PixelTopologySummary:
    """
    Extract exact 2D schematic/polygon topological invariants from a grayscale/binary image matrix (Fixes FGA-05):
      1) Normalized gradient sharpness score in [0, 1];
      2) 8-connected foreground wire/segment component count `c`;
      3) Exact cyclomatic first Betti number `B1` via Kong-Rosenfeld planar digital topology duality:
         number of 4-connected interior background cavities enclosed by the 8-connected foreground mask!
      4) Dangling wire endpoints & topological junction estimates.
    """
    arr = np.asarray(image_grid, dtype=np.float64)
    if arr.ndim != 2 or arr.size == 0:
        raise ValueError("image_grid must be a non-empty 2D matrix.")

    # Normalize intensity into [0.0, 1.0] if 0..255 uint8 values were passed
    max_v = float(np.max(arr))
    if max_v > 1.0:
        arr = arr / 255.0

    # Sharpness score: high contrast crisp binary/line drawing -> near 1.0; flat blurry wash -> < 0.45
    if arr.shape[0] >= 3 and arr.shape[1] >= 3:
        gy = np.abs(np.diff(arr, axis=0))
        gx = np.abs(np.diff(arr, axis=1))
        p98_grad = float(np.percentile(gy, 98)) * 0.5 + float(np.percentile(gx, 98)) * 0.5
        sharpness = float(np.clip(p98_grad / 0.55, 0.0, 1.0))
    else:
        sharpness = float(np.clip(np.std(arr) * 2.0, 0.0, 1.0))

    # Pad with a guaranteed 1-pixel background border so exterior background forms a single connected component
    fg_raw = arr >= foreground_threshold
    fg = np.pad(fg_raw, pad_width=1, mode="constant", constant_values=False)

    if not np.any(fg):
        return PixelTopologySummary(
            image_sharpness_score=round(sharpness, 4),
            vertex_count=0,
            edge_count=0,
            connected_components=1,
            enclosed_hole_cycles=0,
            dangling_endpoints=0,
        )

    c_fg = _count_connected_components(fg, eight_connected=True)
    bg = ~fg
    c_bg = _count_connected_components(bg, eight_connected=False)
    # Subtract 1 for the outer padded background component -> exact enclosed cycle rank B1!
    betti_holes = max(0, c_bg - 1)

    # Detect dangling 1-neighbor wire tips and >=3-branch junctions on 1-pixel wire centrelines
    h, w = fg.shape
    endpoints = 0
    raw_junctions = 0
    ys, xs = np.where(fg)
    for y, x in zip(ys.tolist(), xs.tolist()):
        nb_patch = fg[y - 1 : y + 2, x - 1 : x + 2]
        # Count transitions 0->1 around the 8-neighborhood perimeter (Guo-Hall crossing number)
        ring = [
            bool(fg[y - 1, x]),
            bool(fg[y - 1, x + 1]),
            bool(fg[y, x + 1]),
            bool(fg[y + 1, x + 1]),
            bool(fg[y + 1, x]),
            bool(fg[y + 1, x - 1]),
            bool(fg[y, x - 1]),
            bool(fg[y - 1, x - 1]),
        ]
        transitions = sum(1 for i in range(8) if (not ring[i]) and ring[(i + 1) % 8])
        if transitions == 1 and int(np.sum(nb_patch)) <= 3:
            endpoints += 1
        elif transitions >= 3:
            raw_junctions += 1

    # Cluster nearby junction pixels into logical graph vertices
    # a plain closed loop has no junction; it counts as one vertex carrying a self-loop
    logical_vertices = max(c_fg, (raw_junctions + 1) // 2 + endpoints)
    logical_edges = max(0, betti_holes + logical_vertices - c_fg)

    return PixelTopologySummary(
        image_sharpness_score=round(sharpness, 4),
        vertex_count=logical_vertices,
        edge_count=logical_edges,
        connected_components=max(1, c_fg),
        enclosed_hole_cycles=betti_holes,
        dangling_endpoints=endpoints,
    )


_SYM = r"(angle_[A-Z]|[A-Za-z]_?[0-9]+|[A-Za-z]_[A-Za-z]|[A-Z]{2}|[A-Za-z])"
_AND = r"(?:\s*(?:,|and|&|और|तथा|மற்றும்|\|\|)\s*)+"


def _canon(sym: str) -> str:
    m = re.fullmatch(r"([A-Za-z])([0-9]+)", sym)
    return f"{m.group(1)}_{m.group(2)}" if m else sym


def extract_prose_givens(problem_text: str) -> ProseGivens:
    """Read `symbol = value` pairs and the stated series/parallel structure from Hindi, Tamil or English text.

    Only what is written is returned. The angle sum of a triangle is a theorem, so it is set when a triangle is named.
    """
    text = clean_text(problem_text)
    text = re.sub(r"[∠](?=\s*[A-Z]\b)\s*", "angle_", text)
    symbols: Dict[str, float] = {}
    for m in re.finditer(rf"(?<![A-Za-z0-9_*+/^(.-]){_SYM}\s*=\s*(-?[0-9]+(?:\.[0-9]+)?)(?![0-9]*\s*[*/+^(]|[0-9.]*[A-Za-z]_|\s*-\s*[0-9A-Za-z])", text):
        before = text[: m.start()].rstrip()[-1:]
        if before and before in "+-*/^=":
            continue  # tail of a longer equation, not a given
        symbols[_canon(m.group(1))] = float(m.group(2))

    # drop values and units so "R_2 = 6 ओम और R_3 = 12 ओम समानांतर" reads "R_2 और R_3 समानांतर"
    unit = r"(?:Ω|ohms?|ओम|ओह्म|ஓம்|V|volts?|वोल्ट|வோல்ட்)"
    flat = re.sub(rf"\s*=\s*-?[0-9.]+(?<!\.)\s*(?:{unit}(?![A-Za-z_]))?", " ", text)
    group = rf"((?:{_SYM[1:-1]})(?:{_AND}(?:{_SYM[1:-1]}))+)"
    par = r"(?:in parallel|parallel|समानांतर|समान्तर|पार्श्व|பக்க\s*இணைப்ப?ு?|இணையாக|பக்கவாட்டில்|பக்க)"
    filler = r"(?:\s*(?:are|is|connected|both|ohms?|joined|placed|में|आपस|दोनों|இரண்டும்|ஆகியவை|ஆகியன))*\s*"
    groups: List[List[str]] = []
    for m in re.finditer(group + filler + par, flat, re.I):
        g = [_canon(x) for x in re.findall(_SYM, m.group(1))]
        g = [x for x in g if x.startswith("R")]
        if len(g) >= 2 and g not in groups:
            groups.append(g)
    ser = r"(?:in series|series|श्रेणीक्रम|श्रेणी|தொடர்)"
    # "R_1, R_2 and R_3 in series" names all three; taking only the last one would verify a wrong diagram
    series = [_canon(x) for m in re.finditer(rf"((?:{_SYM[1:-1]})(?:{_AND}(?:{_SYM[1:-1]}))*){filler}{ser}", flat, re.I) for x in re.findall(_SYM, m.group(1)) if x.startswith("R")]
    series = [x for x in series if not any(x in g for g in groups)]
    has_parallel = bool(groups) or bool(re.search(r"parallel|समानांतर|समान्तर|पार्श्व|பக்க\s*இணைப்பு|\|\|", text, re.I))
    triangle = re.search(r"triangle|त्रिभुज|முக்கோண|[△∆]", text, re.I)
    return ProseGivens(symbols=symbols, expected_parallel_pairs=1 if has_parallel else 0, expected_angle_sum_deg=180.0 if triangle else None,
                       parallel_groups=groups, series_symbols=list(dict.fromkeys(series)), source_text=text)


def extract_equations(problem_text: str) -> List[str]:
    """Candidate equations written in the text, longest first. Each one still has to pass the parser."""
    out: List[str] = []
    text = re.sub(r"\b(?!angle_)(?:[A-Za-z]{3,}|[a-z]{2}|If|In|So|Is|An|At|By|To|Or|On|Of|We)\b", "\n", clean_text(problem_text))  # ordinary words separate candidates
    for part in re.split(r"[^A-Za-z0-9_.()\[\]+\-−×*/÷^²³= ]|\.(?=\s|$)", text):
        part = " ".join(part.split())
        if part.count("=") != 1 or not all(x.strip() for x in part.split("=")) or not re.search(r"[A-Za-z]", part):
            continue
        if re.fullmatch(r"[A-Za-z_]\w* ?= ?-?[0-9.]+ ?[A-Za-z]?", part, re.ASCII):  # a stated value with its unit, not an equation to solve
            continue
        if part not in out:
            out.append(part)
    return sorted(out, key=len, reverse=True)
