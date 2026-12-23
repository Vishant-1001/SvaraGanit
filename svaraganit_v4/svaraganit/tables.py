"""Table import (JSON, HTML with spans, Markdown, CSV), multi-level headers, header-pinned speech and cell arithmetic."""

from __future__ import annotations

import csv
import io
import json
import re
from fractions import Fraction
from html.parser import HTMLParser
from typing import Any, List, Optional, Sequence, Tuple

from .lexicon import LEX, clean_text, format_number
from .models import DataTableSpec, LocaleCode, TableCellSpec, VerificationTier

MAX_ROWS, MAX_COLS, MAX_CHARS = 60, 24, 60_000
_MISSING = {"", "-", "–", "—", "na", "n/a", "nil", "null", "?", "..", "…", "x"}
_UNITS = [("%", r"%|percent|pct|प्रतिशत|சதவீதம்"), ("INR lakh", r"(?:₹|rs\.?|inr)?\s*(?:in\s*)?(?:₹\s*)?(?:lakhs?|लाख|இலட்சம்|லட்சம்)"),
          ("INR crore", r"crores?|करोड़|கோடி"), ("INR", r"₹|\brs\b|\binr\b|रुपये|ரூபாய்"), ("kg", r"\bkg\b"), ("tonnes", r"\btonnes?\b")]
_NUM = re.compile(r"^(?:₹|rs\.?|inr|\$|€|£)?\s*([-+]?\d[\d,]*(?:\.\d+)?|\.\d+)[^\d]*$", re.I)

Grid = List[List[Tuple[str, bool]]]  # (text, is_header)


class TableError(ValueError):
    def __init__(self, message: str, code: str) -> None:
        super().__init__(message)
        self.code = code


def parse_value(raw: str) -> Optional[Fraction]:
    text = clean_text(raw).replace("−", "-").strip()
    if text.lower() in _MISSING:
        return None
    if re.fullmatch(r"\(\s*[\d,.]+\s*\)", text):  # accounting negative
        text = "-" + text.strip("() ")
    m = _NUM.match(text)
    if not m:
        return None
    try:
        return Fraction(m.group(1).replace(",", ""))
    except ValueError:
        return None


def _unit(*texts: str) -> List[str]:
    found: List[str] = []
    for t in texts:
        for name, pat in _UNITS:
            if re.search(pat, t, re.I) and name not in found and not (name == "INR" and found):
                found.append(name)
    return found


class _HTMLTable(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.rows: List[List[Tuple[str, bool, int, int]]] = []
        self.cell: Optional[List[Any]] = None
        self.caption = ""
        self.in_caption = False
        self.tables = 0
        self.skip = 0

    def _close(self) -> None:
        if self.cell is not None and self.rows:
            self.rows[-1].append((" ".join(self.cell[0].split()), *self.cell[1:]))
        self.cell = None

    def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None:
        a = dict(attrs)
        if tag in ("script", "style"):
            self.skip += 1
        elif tag == "table":
            self.tables += 1
        elif self.tables == 1 and tag == "tr":
            self._close()
            self.rows.append([])
        elif self.tables == 1 and tag in ("td", "th"):
            self._close()

            def span(k: str) -> int:
                v = a.get(k) or "1"
                return min(max(int(v), 1), MAX_ROWS) if v.isdigit() else 1

            self.cell = ["", tag == "th", span("rowspan"), span("colspan")]
        elif tag == "caption":
            self.in_caption = True

    def handle_endtag(self, tag: str) -> None:
        if tag in ("script", "style"):
            self.skip = max(0, self.skip - 1)
        elif tag in ("td", "th", "tr"):
            self._close()
        elif tag == "caption":
            self.in_caption = False
        elif tag == "table":
            self._close()

    def handle_data(self, data: str) -> None:
        if self.skip:
            return
        if self.in_caption:
            self.caption += data
        elif self.cell is not None:
            self.cell[0] += data


def _html_grid(text: str, issues: List[str]) -> Tuple[Grid, str]:
    p = _HTMLTable()
    p.feed(text)
    p.close()
    if p.tables == 0:
        raise TableError("No table was found in this HTML.", "NO_TABLE")
    if p.tables > 1:
        issues.append("MULTIPLE_TABLES_FIRST_USED")
    placed: dict[Tuple[int, int], Tuple[str, bool]] = {}
    width = 0
    for r, row in enumerate(p.rows):
        c = 0
        for text_, head, rs, cs in row:
            while (r, c) in placed:
                c += 1
            for dr in range(rs):
                for dc in range(cs):
                    if (r + dr, c + dc) in placed:
                        issues.append("OVERLAPPING_SPANS")
                    if r + dr < len(p.rows):
                        placed[(r + dr, c + dc)] = (text_, head)
            c += cs
            width = max(width, c)
    if width > MAX_COLS or len(p.rows) > MAX_ROWS:
        raise TableError("The table is too large.", "TOO_LARGE")
    grid: Grid = []
    for r in range(len(p.rows)):
        if any((r, c) not in placed for c in range(width)):
            issues.append("RAGGED_ROWS")
        grid.append([placed.get((r, c), ("", False)) for c in range(width)])
    return grid, p.caption.strip()


def _text_grid(text: str, issues: List[str]) -> Tuple[Grid, Optional[int]]:
    lines = [ln.strip() for ln in text.strip().splitlines() if ln.strip()]
    md = sum("|" in ln for ln in lines) >= max(1, len(lines) - 1)
    header_rows: Optional[int] = None
    rows: List[List[str]] = []
    if md:
        for ln in lines:
            if re.fullmatch(r"[|\-\s:]+", ln) and "-" in ln:
                header_rows = header_rows or len(rows)
                continue
            ln = re.sub(r"^\||\|$", "", ln)
            rows.append([c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", ln)])
    else:
        first = lines[0] if lines else ""
        delim = "\t" if "\t" in first else ";" if first.count(";") > first.count(",") else ","
        rows = [[c.strip() for c in r] for r in csv.reader(io.StringIO(text.strip()), delimiter=delim) if any(c.strip() for c in r)]
    if not rows:
        raise TableError("The table is empty.", "NO_TABLE")
    width = max(len(r) for r in rows)
    if any(len(r) != width for r in rows):
        issues.append("RAGGED_ROWS")
        rows = [r + [""] * (width - len(r)) for r in rows]
    return [[(c, False) for c in r] for r in rows], header_rows


def _json_grid(text: str, issues: List[str]) -> Tuple[Grid, Optional[int]]:
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise TableError("This is not valid JSON.", "BAD_JSON") from exc
    if isinstance(data, dict) and "rows" in data:
        head, rows = data.get("headers") or data.get("columns") or [], data["rows"]
        if head and not isinstance(head[0], list):
            head = [head]
        grid_rows, hr = [*head, *rows], len(head) or None
    elif isinstance(data, list) and data and all(isinstance(r, dict) for r in data):
        keys = list(data[0])
        if any(list(r) != keys for r in data):
            issues.append("RAGGED_ROWS")
            keys = list(dict.fromkeys(k for r in data for k in r))
        grid_rows, hr = [keys] + [[r.get(k) for k in keys] for r in data], 1
    elif isinstance(data, list) and data and all(isinstance(r, list) for r in data):
        grid_rows, hr = data, None
    else:
        raise TableError("JSON must be a list of rows, a list of records, or {headers, rows}.", "BAD_JSON")
    if any(isinstance(c, (dict, list)) for r in grid_rows for c in r):
        raise TableError("Nested JSON cells are not supported.", "BAD_JSON")
    width = max(len(r) for r in grid_rows)
    if any(len(r) != width for r in grid_rows):
        issues.append("RAGGED_ROWS")
    return [[("" if c is None else str(c), False) for c in list(r) + [None] * (width - len(r))] for r in grid_rows], hr


def compile_data_table(table_id: str, title: str, raw_table_text: str, caption: str = "", unit_hint: Optional[str] = None, fmt: str = "auto") -> DataTableSpec:
    """Compile text into a header-pinned table. Tier 1 needs complete structure; anything inferred or missing is disclosed."""
    issues: List[str] = []
    text = clean_text(raw_table_text or "")

    def abstain(code: str) -> DataTableSpec:
        return DataTableSpec(table_id=table_id, title=title, caption=caption, column_headers=[], row_headers=[], issues=[code], verification_tier=VerificationTier.TIER_3_ABSTAINED)

    if len(text) > MAX_CHARS:
        return abstain("TOO_LARGE")
    if not text.strip():
        return abstain("NO_TABLE")
    if fmt == "auto":
        s = text.lstrip()
        fmt = "html" if s.startswith("<") else "json" if s[0] in "[{" else "text"
    header_rows: Optional[int] = None
    try:
        if fmt == "html":
            grid, cap = _html_grid(text, issues)
            caption = caption or cap
        elif fmt == "json":
            grid, header_rows = _json_grid(text, issues)
        else:
            grid, header_rows = _text_grid(text, issues)
    except TableError as exc:
        return abstain(exc.code)
    if len(grid) < 2 or len(grid[0]) < 2:
        return abstain("NO_TABLE")
    if len(grid) > MAX_ROWS or len(grid[0]) > MAX_COLS:
        return abstain("TOO_LARGE")
    width = len(grid[0])

    def numeric_row(row: Sequence[Tuple[str, bool]]) -> bool:
        body = [c for c in row[1:] if c[0]]
        vals = [parse_value(c[0]) for c in body]
        # plain years ("2024") are header material, not data
        return bool(body) and sum(v is not None and not re.fullmatch(r"(FY\s*)?(19|20)\d\d([-/]\d{2,4})?", c[0], re.I) for v, c in zip(vals, body)) * 2 > len(body)

    def data_row(row: Sequence[Tuple[str, bool]]) -> bool:
        """A row of numbers, or a labelled row whose values are all missing. A sub-header has words."""
        return numeric_row(row) or bool(row[0][0]) and all(c[0].strip().lower() in _MISSING or not c[0].strip() for c in row[1:])

    th_rows = 0
    while th_rows < len(grid) and all(h for _, h in grid[th_rows]):
        th_rows += 1
    if th_rows:
        header_rows = th_rows
    if header_rows is None:
        header_rows = next((i for i, r in enumerate(grid) if (data_row(r) if i else numeric_row(r))), 0)
        if header_rows == 0:
            return abstain("NO_HEADERS")
        if header_rows > 1:
            issues.append("HEADERS_INFERRED")
    elif header_rows < len(grid) and not data_row(grid[header_rows]) and any(data_row(r) for r in grid[header_rows + 1 :]) and not th_rows:
        # Markdown can mark only one header row; a second non-numeric row is a sub-header, and that is an inference
        header_rows = next(i for i, r in enumerate(grid) if i >= header_rows and data_row(r))  # type: ignore[operator]
        issues.append("HEADERS_INFERRED")
    if header_rows >= len(grid):
        return abstain("NO_DATA")

    body = grid[header_rows:]
    row_cols = 0
    while row_cols < width - 1 and all(r[row_cols][1] for r in body):
        row_cols += 1
    if not row_cols:
        row_cols = 1
        while row_cols < width - 1 and all(parse_value(r[row_cols][0]) is None and r[row_cols][0].strip().lower() not in _MISSING for r in body):
            row_cols += 1

    # carry spanned group headers to the right (text formats leave the repeated cells blank)
    head = [[c[0] for c in r] for r in grid[:header_rows]]
    if fmt != "html":
        for r in range(header_rows - 1):
            for c in range(row_cols + 1, width):
                if not head[r][c]:
                    head[r][c] = head[r][c - 1]
        for r in range(1, len(body)):  # and grouped row labels downwards
            for c in range(row_cols - 1):
                if not body[r][c][0]:
                    body[r][c] = body[r - 1][c]
    col_paths: List[List[str]] = []
    for c in range(row_cols, width):
        path: List[str] = []
        for r in range(header_rows):
            if head[r][c] and (not path or path[-1] != head[r][c]):
                path.append(head[r][c])
        col_paths.append(path)
    row_paths: List[List[str]] = []
    for r in body:
        path = []
        for c in range(row_cols):
            if r[c][0] and (not path or path[-1] != r[c][0]):
                path.append(r[c][0])
        row_paths.append(path)
    if any(not p for p in col_paths) or any(not p for p in row_paths):
        issues.append("BLANK_HEADERS")
    if len({tuple(p) for p in col_paths}) < len(col_paths) or len({tuple(p) for p in row_paths}) < len(row_paths):
        issues.append("DUPLICATE_HEADERS")

    cells: List[TableCellSpec] = []
    missing = bad = 0
    table_units = [unit_hint] if unit_hint else _unit(title, caption)
    for ri, r in enumerate(body):
        for ci in range(width - row_cols):
            raw = r[row_cols + ci][0]
            val = parse_value(raw)
            is_missing = raw.strip().lower() in _MISSING
            missing += is_missing
            bad += val is None and not is_missing
            own, col_u = _unit(raw), _unit(*col_paths[ci])
            if own and col_u and own[0] != col_u[0]:
                issues.append("AMBIGUOUS_UNITS")
            unit = (own or col_u or table_units or [None])[0]
            cells.append(TableCellSpec(row_idx=ri, col_idx=ci, row_header=", ".join(row_paths[ri]), col_header=", ".join(col_paths[ci]), raw_value=raw,
                                       numeric_value=None if val is None else float(val), unit=unit, row_path=row_paths[ri], col_path=col_paths[ci], missing=is_missing))
    if len(set(table_units)) > 1:
        issues.append("AMBIGUOUS_UNITS")
    if missing:
        issues.append("MISSING_VALUES")
    if bad:
        issues.append("NON_NUMERIC_VALUES")
    for ri, p in enumerate(row_paths):  # a declared total must equal the sum above it
        if p and re.fullmatch(r"(grand )?total|कुल|योग|மொத்தம்", p[-1].strip(), re.I):
            for ci in range(width - row_cols):
                col = [parse_value(body[k][row_cols + ci][0]) for k in range(ri)]
                tot = parse_value(body[ri][row_cols + ci][0])
                if tot is not None and all(v is not None for v in col) and "%" not in body[ri][row_cols + ci][0] and sum(col, Fraction(0)) != tot:  # type: ignore[arg-type]
                    issues.append("TOTAL_MISMATCH")
    issues = list(dict.fromkeys(issues))
    return DataTableSpec(
        table_id=table_id, title=title, caption=caption, column_headers=[", ".join(p) for p in col_paths], row_headers=[", ".join(p) for p in row_paths], cells=cells,
        column_paths=col_paths, row_paths=row_paths, row_header_names=[head[-1][c] for c in range(row_cols)], issues=issues,
        verification_tier=VerificationTier.TIER_2_DISCLOSED_AMBIGUITY if issues else VerificationTier.TIER_1_VERIFIED)


def get_cell(table: DataTableSpec, row: int, col: int) -> TableCellSpec:
    hit = next((c for c in table.cells if c.row_idx == row and c.col_idx == col), None)
    if hit is None:
        raise IndexError(f"Cell ({row}, {col}) out of bounds for table {table.table_id}.")
    return hit


def verbalize_table_cell(table: DataTableSpec, row_idx: int, col_idx: int, locale: LocaleCode = LocaleCode.HI) -> str:
    """Announce a cell with its full row and column header path."""
    t = LEX["table"][locale.value]
    c = get_cell(table, row_idx, col_idx)
    if c.missing:
        return f"{t['row']} {c.row_header}, {t['col']} {c.col_header}: {t['missing']}"
    value = c.raw_value
    if c.unit and c.unit not in ("%",) and c.unit.split()[-1].lower() not in c.raw_value.lower():
        value = f"{value} {c.unit}"
    return f"{t['row']} {c.row_header}, {t['col']} {c.col_header}: {t['value']} {value}"


OPS = ("sum", "average", "difference", "ratio", "percent_of", "percent_change", "compare")


def table_operation(table: DataTableSpec, op: str, refs: Sequence[Tuple[int, int]], result_symbol: str = "P") -> dict:
    """Bind an operation to real cells and return the setup line (not the answer) plus the operand cells."""
    if op not in OPS:
        raise TableError(f"Unknown operation {op!r}.", "BAD_OPERATION")
    refs = [(int(r), int(c)) for r, c in refs]
    need = 1 if op in ("sum", "average") else 2
    if len(refs) < need or (need == 2 and len(refs) != 2):
        raise TableError("Choose two cells for this operation." if need == 2 else "Choose at least one cell.", "NEEDS_CELLS")
    if len(set(refs)) != len(refs):
        raise TableError("The same cell was chosen twice.", "NEEDS_CELLS")
    cells = [get_cell(table, r, c) for r, c in refs]
    if any(c.numeric_value is None for c in cells):
        raise TableError("A chosen cell has no numeric value.", "MISSING_VALUES")
    units = {c.unit for c in cells}
    if len(units) > 1:
        raise TableError("The chosen cells have different units.", "AMBIGUOUS_UNITS")
    vals = [parse_value(c.raw_value) for c in cells]
    texts = [format_number(v, True) if v is not None and v >= 0 else f"({format_number(v or Fraction(0), True)})" for v in vals]
    texts = [t if "/" not in t else f"({t})" for t in texts]
    if op in ("ratio", "percent_of") and vals[1] == 0 or op == "percent_change" and vals[0] == 0:
        raise TableError("The base value is zero, so this is not defined.", "DIVIDE_BY_ZERO")
    if op == "compare":
        rel = "equal" if vals[0] == vals[1] else "greater" if vals[0] > vals[1] else "less"  # type: ignore[operator]
        return {"op": op, "relation": rel, "cells": cells, "setup": None}
    a, b = texts[0], texts[-1]
    rhs = {"sum": " + ".join(texts), "average": f"({' + '.join(texts)})/{len(texts)}", "difference": f"{a} - {b}", "ratio": f"{a}/{b}",
           "percent_of": f"({a}/{b})*100", "percent_change": f"(({b} - {a})/{a})*100"}[op]
    return {"op": op, "cells": cells, "setup": f"{result_symbol} = {rhs}"}
