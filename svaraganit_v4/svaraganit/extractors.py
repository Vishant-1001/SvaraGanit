"""Real NumPy 2D Raster Topology Analyzer (Betti B1 via Euler Planar Cavity Duality), Prose Parser & Multi-Header DI Table Compiler."""

from __future__ import annotations

from collections import deque
import re
from typing import Dict, List, Optional, Sequence, Tuple
import numpy as np

from .models import (
    DataTableSpec,
    LocaleCode,
    PixelTopologySummary,
    ProseGivens,
    TableCellSpec,
    VerificationTier,
)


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
    logical_vertices = max(c_fg, (raw_junctions + 1) // 2 + endpoints)
    if betti_holes >= 1 and logical_vertices < 2:
        logical_vertices = 3
    logical_edges = max(0, betti_holes + logical_vertices - c_fg)

    return PixelTopologySummary(
        image_sharpness_score=round(sharpness, 4),
        vertex_count=logical_vertices,
        edge_count=logical_edges,
        connected_components=max(1, c_fg),
        enclosed_hole_cycles=betti_holes,
        dangling_endpoints=endpoints,
    )


def extract_prose_givens(problem_text: str) -> ProseGivens:
    """
    Deterministically extract numeric symbol bindings (e.g., R_1 = 4, R2 = 6 Ω, V = 12V, angle_A = 60)
    and parallel/triangle structural cues from Hindi, Tamil, or English STEM prose.
    """
    normalized = problem_text.translate(
        str.maketrans("०१२३४५६७८९௦௧௨௩௪௫௬௭௮௯", "01234567890123456789")
    )
    symbols: Dict[str, float] = {}
    for m in re.finditer(r"\b([A-Za-z]+(?:_?[0-9A-Za-z]+)?)\s*=\s*(-?[0-9]+(?:\.[0-9]+)?)", normalized):
        raw_sym, raw_val = m.group(1), float(m.group(2))
        # Canonicalize R1 -> R_1 while leaving angle_A or V untouched
        m_sub = re.fullmatch(r"([A-Za-z])([0-9]+)", raw_sym)
        sym = f"{m_sub.group(1)}_{m_sub.group(2)}" if m_sub else raw_sym
        symbols[sym] = raw_val

    parallel_cues = len(
        re.findall(
            r"(?:parallel|समानांतर|पार्श्व|பக்க\s*இணைப்பு|\|\|)",
            normalized,
            flags=re.IGNORECASE,
        )
    )
    angle_sum: Optional[float] = None
    if re.search(r"(?:triangle|त्रिभुज|முக்கோணம்)", normalized, flags=re.IGNORECASE):
        angle_sum = 180.0

    return ProseGivens(
        symbols=symbols,
        expected_parallel_pairs=1 if parallel_cues > 0 else 0,
        expected_angle_sum_deg=angle_sum,
    )


def compile_data_table(
    table_id: str,
    title: str,
    raw_table_text: str,
    caption: str = "",
    unit_hint: Optional[str] = None,
) -> DataTableSpec:
    """
    Compile a CSV or Markdown pipe multi-header Data Interpretation table (IBPS/SSC/CUET/NCERT)
    into a header-pinned DataTableSpec with numeric extraction and integrity checks.
    """
    lines = [ln.strip() for ln in raw_table_text.strip().splitlines() if ln.strip()]
    parsed_rows: List[List[str]] = []
    for ln in lines:
        if re.fullmatch(r"[\|\-\s:]+", ln):
            continue
        if "|" in ln:
            parts = [c.strip() for c in ln.strip("|").split("|")]
        else:
            parts = [c.strip() for c in ln.split(",")]
        if any(parts):
            parsed_rows.append(parts)

    if len(parsed_rows) < 2 or len(parsed_rows[0]) < 2:
        return DataTableSpec(
            table_id=table_id,
            title=title,
            caption=caption,
            column_headers=[],
            row_headers=[],
            cells=[],
            verification_tier=VerificationTier.TIER_3_ABSTAINED,
        )

    col_headers = parsed_rows[0]
    width = len(col_headers)
    if any(len(r) != width for r in parsed_rows[1:]):
        return DataTableSpec(
            table_id=table_id,
            title=title,
            caption=caption,
            column_headers=col_headers,
            row_headers=[r[0] for r in parsed_rows[1:] if r],
            cells=[],
            verification_tier=VerificationTier.TIER_2_DISCLOSED_AMBIGUITY,
        )

    row_headers: List[str] = []
    cells: List[TableCellSpec] = []
    for r_idx, row in enumerate(parsed_rows[1:]):
        r_head = row[0]
        row_headers.append(r_head)
        for c_idx in range(1, width):
            raw_cell = row[c_idx]
            cleaned_num = raw_cell.replace(",", "")
            m_num = re.search(r"-?[0-9]+(?:\.[0-9]+)?", cleaned_num)
            num_val = float(m_num.group(0)) if m_num else None
            detected_unit = unit_hint
            if "%" in raw_cell:
                detected_unit = "%"
            elif "₹" in raw_cell or "Rs" in raw_cell:
                detected_unit = "INR"
            cells.append(
                TableCellSpec(
                    row_idx=r_idx,
                    col_idx=c_idx - 1,
                    row_header=r_head,
                    col_header=col_headers[c_idx],
                    raw_value=raw_cell,
                    numeric_value=num_val,
                    unit=detected_unit,
                )
            )

    return DataTableSpec(
        table_id=table_id,
        title=title,
        caption=caption,
        column_headers=col_headers[1:],
        row_headers=row_headers,
        cells=cells,
        verification_tier=VerificationTier.TIER_1_VERIFIED,
    )


def verbalize_table_cell(table: DataTableSpec, row_idx: int, col_idx: int, locale: LocaleCode = LocaleCode.HI) -> str:
    """Header-pinned screen-reader announcement so blind DI exam takers never lose row/column context."""
    match = next((c for c in table.cells if c.row_idx == row_idx and c.col_idx == col_idx), None)
    if not match:
        raise IndexError(f"Cell ({row_idx}, {col_idx}) out of bounds for table {table.table_id}.")
    if locale == LocaleCode.HI:
        return f"पंक्ति {match.row_header}, स्तंभ {match.col_header}: मान {match.raw_value}"
    if locale == LocaleCode.TA:
        return f"வரிசை {match.row_header}, நெடுவரிசை {match.col_header}: மதிப்பு {match.raw_value}"
    return f"Row {match.row_header}, Column {match.col_header}: {match.raw_value}"
