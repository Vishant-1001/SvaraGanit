"""Draws the original line figures shipped with the bundled packs and used as compiler fixtures (SVG text, no third-party art)."""

from __future__ import annotations

from typing import List, Sequence, Tuple
from xml.sax.saxutils import escape

INK = 'stroke="currentColor" stroke-width="3" fill="none"'


class Figure:
    def __init__(self, w: int, h: int, title: str) -> None:
        self.w, self.h, self.title, self.parts = w, h, title, []  # type: ignore[var-annotated]

    def wire(self, *pts: Tuple[int, int]) -> "Figure":
        self.parts.append(f'<polyline points="{" ".join(f"{x},{y}" for x, y in pts)}" {INK}/>')
        return self

    def dot(self, x: int, y: int) -> "Figure":
        self.parts.append(f'<circle cx="{x}" cy="{y}" r="6" fill="currentColor"/>')
        return self

    def text(self, x: int, y: int, s: str, anchor: str = "middle") -> "Figure":
        self.parts.append(f'<text x="{x}" y="{y}" font-size="18" fill="currentColor" text-anchor="{anchor}">{escape(s)}</text>')
        return self

    def resistor(self, a: Tuple[int, int], b: Tuple[int, int], label: str = "") -> "Figure":
        """A 60x24 box centred between a and b, with leads."""
        (x0, y0), (x1, y1) = a, b
        cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
        if y0 == y1:
            self.wire(a, (cx - 30, cy)).wire((cx + 30, cy), b)
            self.parts.append(f'<rect x="{cx - 30}" y="{cy - 12}" width="60" height="24" {INK}/>')
            return self.text(cx, cy - 22, label) if label else self
        self.wire(a, (cx, cy - 30)).wire((cx, cy + 30), b)
        self.parts.append(f'<rect x="{cx - 12}" y="{cy - 30}" width="24" height="60" {INK}/>')
        return self.text(cx + 20, cy + 6, label, "start") if label else self

    def battery(self, a: Tuple[int, int], b: Tuple[int, int], label: str = "") -> "Figure":
        """Vertical cell: long plate towards a."""
        (x, y0), (_, y1) = a, b
        cy = (y0 + y1) // 2
        self.wire(a, (x, cy - 8)).wire((x - 26, cy - 8), (x + 26, cy - 8)).wire((x - 13, cy + 8), (x + 13, cy + 8)).wire((x, cy + 8), b)
        return self.text(x - 34, cy + 6, label, "end") if label else self

    def svg(self) -> str:
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" role="img"><title>{escape(self.title)}</title>{"".join(self.parts)}</svg>')


def series_parallel(labels: Sequence[str] = ("R1", "R2", "R3"), cell: str = "V", title: str = "R1 in series with R2 parallel to R3") -> str:
    f = Figure(520, 300, title)
    f.battery((90, 40), (90, 260), cell).resistor((90, 40), (290, 40), labels[0]).wire((290, 40), (430, 40)).wire((90, 260), (430, 260))
    f.resistor((290, 40), (290, 260), labels[1]).resistor((430, 40), (430, 260), labels[2])
    return f.dot(290, 40).dot(290, 260).svg()


def parallel(labels: Sequence[str] = ("R1", "R2"), cell: str = "V", title: str = "Resistors in parallel") -> str:
    n = len(labels)
    f = Figure(200 + 130 * n, 300, title)
    end = 90 + 130 * n
    f.battery((90, 40), (90, 260), cell).wire((90, 40), (end, 40)).wire((90, 260), (end, 260))
    for i, s in enumerate(labels):
        x = 220 + 130 * i
        f.resistor((x, 40), (x, 260), s)
        if i < n - 1:
            f.dot(x, 40).dot(x, 260)
    return f.svg()


def series(labels: Sequence[str] = ("R1", "R2"), cell: str = "V", title: str = "Resistors in series") -> str:
    n = len(labels)
    f = Figure(200 + 160 * n, 300, title)
    end = 90 + 160 * n
    f.battery((90, 60), (90, 260), cell).wire((90, 260), (end, 260), (end, 60))
    for i, s in enumerate(labels):
        f.resistor((90 + 160 * i, 60), (250 + 160 * i, 60), s)
    return f.svg()


def crossing(title: str = "Two wires cross without a joining dot") -> str:
    """A lead crosses another wire with no dot: joined or not is a real reading ambiguity."""
    f = Figure(660, 340, title)
    f.battery((80, 60), (80, 300), "V").wire((80, 60), (320, 60)).wire((80, 300), (540, 300))
    f.resistor((200, 60), (200, 180), "R1").wire((200, 180), (540, 180)).resistor((540, 180), (540, 300), "R3")
    f.resistor((320, 60), (320, 160), "R2").wire((320, 160), (320, 300))
    return f.svg()


def bridge() -> str:
    f = Figure(560, 360, "Bridge network")
    f.battery((70, 40), (70, 320), "V").wire((70, 40), (430, 40)).wire((70, 320), (430, 320))
    f.resistor((200, 40), (200, 180), "R1").resistor((200, 180), (200, 320), "R2").resistor((430, 40), (430, 180), "R3").resistor((430, 180), (430, 320), "R4")
    f.resistor((200, 180), (430, 180), "R5")
    return f.dot(200, 40).dot(200, 320).dot(200, 180).dot(430, 180).svg()


def triangle(names: Sequence[str] = "ABC", angles: Sequence[str] = ("", "", ""), pts: List[Tuple[int, int]] | None = None) -> str:
    p = pts or [(60, 270), (460, 270), (215, 50)]
    f = Figure(520, 330, f"Triangle {''.join(names)}").wire(*p, p[0])
    cx, cy = sum(x for x, _ in p) / 3, sum(y for _, y in p) / 3
    for (x, y), n, a in zip(p, names, angles):
        d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
        f.text(round(x + (x - cx) / d * 24), round(y + (y - cy) / d * 24) + 6, n)
        if a:
            f.text(round(x - (x - cx) / d * 62), round(y - (y - cy) / d * 40) + 6, a)
    return f.svg()
