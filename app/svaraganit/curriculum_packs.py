"""Bundled offline packs. All problems, figures and numbers are original items written for this project at the stated level.

Pack ids are kept from v5.0. They name a level and language, and do not mean that a board or publisher supplied or approved the item.
Diagram tiers are computed by the real compiler when the packs are built, never written by hand.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

from . import schematics
from .ast_engine import parse_equation_to_ast
from .diagrams import compile_diagram
from .extractors import extract_prose_givens
from .models import DomainKind, LocaleCode, PracticeItem, SvaraPack, WorkedStep
from .tables import compile_data_table

NOTE = "Original practice item written for this project."


def make_series_circuit_bitmap() -> np.ndarray:
    """Bare wire loop used by the v5.0 cycle-rank tests. It contains no components."""
    grid = np.zeros((15, 21), dtype=np.float64)
    grid[2, 2:19] = grid[12, 2:19] = 1.0
    grid[2:13, 2] = grid[2:13, 18] = 1.0
    return grid


def make_series_parallel_circuit_bitmap() -> np.ndarray:
    """Bare wire loop with one inner branch (cycle rank 2, no components)."""
    grid = make_series_circuit_bitmap()
    grid[2:13, 10] = 1.0
    return grid


def _item(kind: str, pid: str, text: str, symbols: Sequence[str], first: str, givens: Optional[Dict[str, float]] = None, steps: Sequence[Tuple[str, str]] = (), relations: Sequence[str] = ()) -> PracticeItem:
    return PracticeItem(item_id=f"{pid}:{kind}", problem_statement=text, allowed_symbols=list(symbols), initial_expression=first, prose_givens=givens or {}, relations=list(relations),
                        steps=[WorkedStep(expression=e, reason=r) for e, r in steps])


def _pack(pid: str, title: str, text: str, domain: DomainKind, loc: LocaleCode, symbols: Sequence[str], first: str, target: str, worked: PracticeItem, transfer: PracticeItem,
          givens: Optional[Dict[str, float]] = None, svg: Optional[str] = None, table: Optional[dict] = None) -> SvaraPack:
    prose = extract_prose_givens(text)
    scene, rel = None, []
    if svg:
        res = compile_diagram(pid, domain, prose, svg=svg)
        scene, rel = res.scene, res.equations
        symbols = list(dict.fromkeys([*symbols, *res.new_symbols]))
    return SvaraPack(pack_id=pid, title=title, problem_statement=text, domain=domain, locale=loc, allowed_symbols=list(symbols), prose_givens=givens if givens is not None else prose.symbols,
                     initial_expression=first, initial_ast=parse_equation_to_ast(first, list(symbols)), scene=scene, relations=rel, diagram_svg=svg,
                     data_table=compile_data_table(pid, **table) if table else None, target_symbol=target, source_note=NOTE, worked_example=worked, transfer=transfer)


HI, TA, EN = LocaleCode.HI, LocaleCode.TA, LocaleCode.EN
_PAR = ["R_p", "R_1", "R_2"]


def build_bundled_curriculum_packs() -> List[SvaraPack]:
    return [p.model_copy(deep=True) for p in _build()]


@lru_cache(maxsize=1)
def _build() -> Tuple[SvaraPack, ...]:
    out: List[SvaraPack] = []

    c1 = "एक परिपथ में V = 12 V की बैटरी है। R_1 = 4 ओम श्रेणीक्रम में है तथा R_2 = 6 ओम और R_3 = 12 ओम समानांतर क्रम में जुड़े हैं। समानांतर भाग का तुल्य प्रतिरोध R_p निकालें।"
    hi_par_worked = _item("worked", "ncert_hi_circuit_10", "R_1 = 3 ओम और R_2 = 6 ओम समानांतर क्रम में हैं। R_p निकालें।", _PAR, "1/R_p = 1/R_1 + 1/R_2", {"R_1": 3, "R_2": 6}, [
        ("1/R_p = 1/3 + 1/6", "दोनों ज्ञात मान रखें।"), ("1/R_p = 2/6 + 1/6", "भिन्नों का हर समान करें।"), ("1/R_p = 3/6", "समान हर वाली भिन्नों के अंश जोड़ें।"),
        ("R_p = 6/3", "दोनों पक्ष पलटें, क्योंकि हमें R_p चाहिए, उसका व्युत्क्रम नहीं।"), ("R_p = 2", "सरल करें। समानांतर प्रतिरोध सबसे छोटे प्रतिरोध से भी कम है।")])
    out.append(_pack("ncert_hi_circuit_10", "कक्षा 10 विज्ञान: समानांतर प्रतिरोध वाला परिपथ", c1, "dc_circuit", HI, ["R_p", "R_1", "R_2", "R_3", "V"], "1/R_p = 1/R_2 + 1/R_3", "R_p", hi_par_worked,
                     _item("transfer", "ncert_hi_circuit_10", "तीन प्रतिरोध R_1 = 12 ओम, R_2 = 12 ओम और R_3 = 6 ओम समानांतर क्रम में हैं। कुल प्रतिरोध R_p निकालें।", ["R_p", "R_1", "R_2", "R_3"], "1/R_p = 1/R_1 + 1/R_2 + 1/R_3",
                           {"R_1": 12, "R_2": 12, "R_3": 6}), svg=schematics.series_parallel(title="R1 श्रेणी में, R2 और R3 समानांतर")))

    out.append(_pack("tn_ta_algebra_09", "வகுப்பு 9 கணிதம்: நேரியல் சமன்பாடு", "சமன்பாட்டைத் தீர்த்து x இன் மதிப்பைக் காண்க: 2*x + 4 = 18", "algebra", TA, ["x"], "2*x + 4 = 18", "x",
                     _item("worked", "tn_ta_algebra_09", "3*x + 6 = 21 ஐத் தீர்க்கவும்.", ["x"], "3*x + 6 = 21", None, [
                         ("3*x + 6 - 6 = 21 - 6", "x உடன் கூட்டப்பட்டுள்ள எண்ணை இரு பக்கமும் கழிக்கவும்."), ("3*x = 15", "இரு பக்கங்களையும் சுருக்கவும்."),
                         ("x = 15/3", "x இன் குணகத்தால் இரு பக்கங்களையும் வகுக்கவும்."), ("x = 5", "சுருக்கவும்.")]),
                     _item("transfer", "tn_ta_algebra_09", "ஒரு எண்ணின் பாதியிலிருந்து 3 ஐக் கழித்தால் 5 கிடைக்கும். அந்த எண் y ஐக் காண்க.", ["y"], "y/2 - 3 = 5")))

    di = ("<table><caption>SHG loans disbursed (₹ lakh)</caption><tr><th rowspan='2'>District</th><th colspan='2'>FY 2024</th><th colspan='2'>FY 2025</th></tr>"
          "<tr><th>Women's groups</th><th>Mixed groups</th><th>Women's groups</th><th>Mixed groups</th></tr>"
          "<tr><th>Madurai</th><td>120</td><td>80</td><td>150</td><td>76</td></tr><tr><th>Varanasi</th><td>200</td><td>90</td><td>260</td><td>108</td></tr><tr><th>Ranchi</th><td>160</td><td>50</td><td>200</td><td>65</td></tr></table>")
    out.append(_pack("ibps_en_di_table", "Data interpretation: growth in group loans", "The table gives loans in lakh rupees. For Madurai women's groups, B_24 = 120 and B_25 = 150. Find the percentage growth P from FY 2024 to FY 2025.",
                     "data_table", EN, ["P", "B_24", "B_25"], "P = ((B_25 - B_24)/B_24)*100", "P",
                     _item("worked", "ibps_en_di_table", "A value rises from B_24 = 50 to B_25 = 65. Find the percentage growth P.", ["P", "B_24", "B_25"], "P = ((B_25 - B_24)/B_24)*100", {"B_24": 50, "B_25": 65}, [
                         ("P = ((65 - 50)/50)*100", "Substitute the two cell values. The earlier year is the base."), ("P = (15/50)*100", "Work out the change."), ("P = 30", "Multiply by 100 and simplify.")]),
                     _item("transfer", "ibps_en_di_table", "Mixed-group loans in Madurai fell from M_24 = 80 to M_25 = 76. Find the percentage fall F.", ["F", "M_24", "M_25"], "F = ((M_24 - M_25)/M_24)*100", {"M_24": 80, "M_25": 76}),
                     givens={"B_24": 120.0, "B_25": 150.0}, table={"title": "SHG loans disbursed (₹ lakh)", "raw_table_text": di}))

    out.append(_pack("ncert_hi_algebra_09", "कक्षा 9 गणित: कोष्ठक वाला समीकरण", "समीकरण को चरणों में हल करें: 3*(x + 2) = 21", "algebra", HI, ["x"], "3*(x + 2) = 21", "x",
                     _item("worked", "ncert_hi_algebra_09", "2*(x + 5) = 16 को हल करें।", ["x"], "2*(x + 5) = 16", None, [
                         ("2*x + 10 = 16", "बाहर का गुणक कोष्ठक के हर पद से गुणा करें।"), ("2*x = 6", "x के साथ जुड़ी संख्या दोनों पक्षों से घटाएँ।"), ("x = 3", "x के गुणांक से दोनों पक्षों को भाग दें।")]),
                     _item("transfer", "ncert_hi_algebra_09", "एक आयत की लंबाई n + 4 और चौड़ाई 5 है। क्षेत्रफल 60 है। n निकालें।", ["n"], "5*(n + 4) = 60")))

    out.append(_pack("ncert_en_triangle_09", "Class 9 geometry: angle sum of a triangle", "In triangle ABC, angle_A = 65 and angle_B = 45 degrees. Find angle_C.", "planar_geometry", EN, ["angle_A", "angle_B", "angle_C"],
                     "angle_A + angle_B + angle_C = 180", "angle_C",
                     _item("worked", "ncert_en_triangle_09", "In triangle ABC, angle_A = 90 and angle_B = 35 degrees. Find angle_C.", ["angle_A", "angle_B", "angle_C"], "angle_A + angle_B + angle_C = 180", {"angle_A": 90, "angle_B": 35}, [
                         ("90 + 35 + angle_C = 180", "Substitute the known angles."), ("125 + angle_C = 180", "Add the known angles."), ("angle_C = 55", "Subtract the same number from both sides.")]),
                     _item("transfer", "ncert_en_triangle_09", "An isosceles triangle PQR has angle_P = 50 degrees, and angle_Q equals angle_R. Find angle_Q.", ["angle_P", "angle_Q"], "angle_P + 2*angle_Q = 180", {"angle_P": 50}),
                     svg=schematics.triangle("ABC", ("65°", "45°", ""), [(60, 270), (420, 270), (174, 26)])))

    cr = "V = 12 V. R_1 = 4 ohm, R_2 = 6 ohm and R_3 = 12 ohm are drawn in the figure. Two wires cross without a joining dot. If the wires do not touch, R_1 and R_3 are in series. Choose a reading, or ask a teacher to confirm the figure, then find S, the sum of R_1 and R_3."
    crossing = _pack("tier2_ambiguous_scan_01", "Circuit with an unclear crossing", cr, "dc_circuit", EN, ["V", "R_1", "R_2", "R_3", "S"], "S = R_1 + R_3", "S",
                     _item("worked", "tier2_ambiguous_scan_01", "R_1 = 2 ohm and R_3 = 7 ohm are in series. Find the total S.", ["S", "R_1", "R_3"], "S = R_1 + R_3", {"R_1": 2, "R_3": 7}, [("S = 2 + 7", "Substitute the known values."), ("S = 9", "Add.")]),
                     _item("transfer", "tier2_ambiguous_scan_01", "R_1 = 5 ohm and R_2 = 8 ohm are in series. Find the total S.", ["S", "R_1", "R_2"], "S = R_1 + R_2", {"R_1": 5, "R_2": 8}), svg=schematics.crossing())
    out.append(crossing)

    t_par = "V = 9 V மின்கலத்துடன் R_1 = 10 ஓம் மற்றும் R_2 = 15 ஓம் பக்க இணைப்பில் உள்ளன. தொகுபயன் மின்தடை R_eq ஐக் காண்க."
    out.append(_pack("ta_circuit_parallel_10", "வகுப்பு 10 அறிவியல்: பக்க இணைப்பு மின்சுற்று", t_par, "dc_circuit", TA, ["R_eq", "R_1", "R_2", "V"], "1/R_eq = 1/R_1 + 1/R_2", "R_eq",
                     _item("worked", "ta_circuit_parallel_10", "R_1 = 4 ஓம், R_2 = 12 ஓம் பக்க இணைப்பில் உள்ளன. R_eq ஐக் காண்க.", ["R_eq", "R_1", "R_2"], "1/R_eq = 1/R_1 + 1/R_2", {"R_1": 4, "R_2": 12}, [
                         ("1/R_eq = 1/4 + 1/12", "தெரிந்த மதிப்புகளைப் பிரதியிடவும்."), ("1/R_eq = 3/12 + 1/12", "பகுதிகளைச் சமமாக்கவும்."), ("1/R_eq = 4/12", "தொகுதிகளைக் கூட்டவும்."),
                         ("R_eq = 12/4", "இரு பக்கங்களையும் தலைகீழாக்கவும்."), ("R_eq = 3", "சுருக்கவும்.")]),
                     _item("transfer", "ta_circuit_parallel_10", "R_1 = 7 ஓம், R_2 = 8 ஓம் தொடர் இணைப்பில் உள்ளன. V = 30 V. மின்னோட்டம் I ஐக் காண்க.", ["I", "V", "R_1", "R_2"], "I = V/(R_1 + R_2)", {"V": 30, "R_1": 7, "R_2": 8}),
                     svg=schematics.parallel(("R1", "R2"), title="R1, R2 பக்க இணைப்பில்")))

    ex = ("| परीक्षा वर्ष | 2023 | | 2024 | |\n|---|---|---|---|---|\n| राज्य | आवेदन | चयन | आवेदन | चयन |\n| बिहार | 800 | 40 | 1000 | 60 |\n| केरल | 500 | 45 | 600 | 48 |\n| असम | 400 | 20 | 480 | - |")
    out.append(_pack("cuet_hi_di_table", "आँकड़ा विश्लेषण: चयन प्रतिशत", "तालिका में आवेदन और चयन की संख्या है। बिहार में 2024 के लिए A = 1000 और C = 60 है। चयन प्रतिशत P निकालें।", "data_table", HI, ["P", "A", "C"], "P = (C/A)*100", "P",
                     _item("worked", "cuet_hi_di_table", "A = 400 आवेदनों में से C = 20 चुने गए। चयन प्रतिशत P निकालें।", ["P", "A", "C"], "P = (C/A)*100", {"A": 400, "C": 20}, [
                         ("P = (20/400)*100", "मान रखें। कुल आवेदन आधार हैं।"), ("P = 2000/400", "अंश को गुणा करें।"), ("P = 5", "सरल करें।")]),
                     _item("transfer", "cuet_hi_di_table", "बिहार में आवेदन D = 800 से बढ़कर E = 1000 हुए। प्रतिशत वृद्धि G निकालें।", ["G", "D", "E"], "G = ((E - D)/D)*100", {"D": 800, "E": 1000}),
                     givens={"A": 1000.0, "C": 60.0}, table={"title": "राज्यवार आवेदन और चयन", "raw_table_text": ex}))

    out.append(_pack("en_rational_algebra_10", "Class 10 algebra: unknown in a denominator", "Solve for x: 6/x + 1 = 4", "algebra", EN, ["x"], "6/x + 1 = 4", "x",
                     _item("worked", "en_rational_algebra_10", "Solve 10/x + 3 = 8.", ["x"], "10/x + 3 = 8", None, [
                         ("10/x = 5", "Subtract the same number from both sides."), ("10 = 5*x", "Multiply both sides by x. This needs x to be different from zero."), ("x = 2", "Divide both sides by the coefficient. The value is allowed because it is not zero.")]),
                     _item("transfer", "en_rational_algebra_10", "A 60 km trip at speed s takes 1 hour less than 3 hours. Find s.", ["s"], "60/s + 1 = 3")))

    out.append(_pack("ta_triangle_09", "வகுப்பு 9 வடிவியல்: முக்கோணத்தின் கோணங்கள்", "முக்கோணம் PQR இல் angle_P = 50, angle_Q = 60. angle_R ஐக் காண்க.", "planar_geometry", TA, ["angle_P", "angle_Q", "angle_R"], "angle_P + angle_Q + angle_R = 180", "angle_R",
                     _item("worked", "ta_triangle_09", "angle_P = 30, angle_Q = 80 எனில் angle_R ஐக் காண்க.", ["angle_P", "angle_Q", "angle_R"], "angle_P + angle_Q + angle_R = 180", {"angle_P": 30, "angle_Q": 80}, [
                         ("30 + 80 + angle_R = 180", "தெரிந்த கோணங்களைப் பிரதியிடவும்."), ("110 + angle_R = 180", "தெரிந்த கோணங்களைக் கூட்டவும்."), ("angle_R = 70", "இரு பக்கமும் அதே எண்ணைக் கழிக்கவும்.")]),
                     _item("transfer", "ta_triangle_09", "ஒரு முக்கோணத்தின் கோணங்கள் t, 2*t, 3*t. t ஐக் காண்க.", ["t"], "t + 2*t + 3*t = 180"),
                     svg=schematics.triangle("PQR", ("50°", "60°", ""), [(60, 290), (420, 290), (270, 38)])))
    return tuple(out)


def get_bundled_pack_map() -> Dict[str, SvaraPack]:
    return {p.pack_id: p for p in build_bundled_curriculum_packs()}


def public_pack(p: SvaraPack) -> dict:
    """What a client may see. Answers are never included."""
    d = p.model_dump(mode="json", exclude={"forbidden_answer_tokens"})
    if d.get("scene"):
        d["scene"]["evidence"] = {k: v for k, v in d["scene"]["evidence"].items() if k != "stroke_width"}
    return d


def item_as_pack(p: SvaraPack, which: str) -> SvaraPack:
    """The transfer or worked item as a pack of its own."""
    it = p.transfer if which == "transfer" else p.worked_example
    if it is None:
        raise KeyError(which)
    return SvaraPack(pack_id=it.item_id, title=p.title, problem_statement=it.problem_statement, domain="algebra", locale=p.locale, allowed_symbols=it.allowed_symbols, prose_givens=it.prose_givens,
                     initial_expression=it.initial_expression, initial_ast=parse_equation_to_ast(it.initial_expression, it.allowed_symbols), relations=it.relations, source_note=p.source_note)
