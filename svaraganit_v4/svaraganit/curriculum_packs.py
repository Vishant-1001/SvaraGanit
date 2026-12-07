"""Authentic Trilingual Indian Curriculum & Competitive-Exam .svara Packs (NCERT Hindi, TN SCERT Tamil, IBPS/CUET DI, TIER_2 Teacher Review)."""

from __future__ import annotations

from typing import Dict, List
import numpy as np

from .ast_engine import parse_equation_to_ast
from .concordance import verify_scene_3way_concordance
from .extractors import analyze_raster_topology_numpy, compile_data_table, extract_prose_givens
from .models import LocaleCode, MSEGScene, SceneEdge, SceneNode, SvaraPack, VerificationTier


def make_series_circuit_bitmap() -> np.ndarray:
    """15x21 binary schematic wire mask of a single closed series loop (1 interior cavity -> Betti B1 = 1)."""
    grid = np.zeros((15, 21), dtype=np.float64)
    grid[2, 2:19] = 1.0
    grid[12, 2:19] = 1.0
    grid[2:13, 2] = 1.0
    grid[2:13, 18] = 1.0
    return grid


def make_series_parallel_circuit_bitmap() -> np.ndarray:
    """15x21 binary schematic wire mask with a parallel split branch across nodes B-C (2 interior cavities -> Betti B1 = 2)."""
    grid = make_series_circuit_bitmap()
    grid[2:13, 10] = 1.0  # Parallel branch bridging top and bottom rails!
    return grid


def build_bundled_curriculum_packs() -> List[SvaraPack]:
    """Build 6 verified, offline-ready trilingual STEM & Data Interpretation packs."""
    packs: List[SvaraPack] = []

    # 1. NCERT Class 10 Hindi Vigyan Ch. 11: Series-Parallel DC Circuit (Verified via real NumPy raster Betti B1 = 2!)
    prose_c1 = "विद्युत परिपथ में V = 12 V बैटरी, R_1 = 4 ओम श्रेणीक्रम में तथा R_2 = 6 ओम और R_3 = 12 ओम समानांतर (parallel) क्रम में जुड़े हैं। तुल्य पार्श्व प्रतिरोध R_p निकालें।"
    givens_c1 = extract_prose_givens(prose_c1)
    pixel_c1 = analyze_raster_topology_numpy(make_series_parallel_circuit_bitmap())
    scene_c1 = verify_scene_3way_concordance(
        prose=givens_c1,
        pixel_summary=pixel_c1,
        vlm_scene=MSEGScene(
            problem_id="ncert_hi_circuit_10",
            domain="dc_circuit",
            nodes=[
                SceneNode(id="A", kind="junction", label="संधि A (बैटरी धनाग्र)"),
                SceneNode(id="B", kind="junction", label="विभाजन संधि B (समानांतर शाखा आरंभ)"),
                SceneNode(id="C", kind="junction", label="वापसी संधि C (समानांतर शाखा संगम)"),
            ],
            edges=[
                SceneEdge(id="E1", kind="battery", u="A", v="C", symbol="V", numeric_value=12.0, unit="V"),
                SceneEdge(id="E2", kind="resistor", u="A", v="B", symbol="R_1", numeric_value=4.0, unit="ohm"),
                SceneEdge(id="E3", kind="resistor", u="B", v="C", symbol="R_2", numeric_value=6.0, unit="ohm"),
                SceneEdge(id="E4", kind="resistor", u="B", v="C", symbol="R_3", numeric_value=12.0, unit="ohm"),
            ],
        ),
    )
    syms_c1 = ["R_p", "R_1", "R_2", "R_3", "V"]
    expr_c1 = "1/R_p = 1/R_2 + 1/R_3"
    packs.append(
        SvaraPack(
            pack_id="ncert_hi_circuit_10",
            title="NCERT कक्षा 10 विज्ञान — समानांतर प्रतिरोध परिपथ",
            problem_statement=prose_c1,
            domain="dc_circuit",
            locale=LocaleCode.HI,
            allowed_symbols=syms_c1,
            prose_givens=givens_c1.symbols,
            initial_expression=expr_c1,
            initial_ast=parse_equation_to_ast(expr_c1, syms_c1),
            scene=scene_c1,
            parallel_resistors=(6.0, 12.0),
            forbidden_answer_tokens=["4", "1.5"],
        )
    )

    # 2. Tamil Nadu SCERT Class 9 Tamil Kanitham: Linear & Rational Algebra
    syms_t1 = ["x"]
    expr_t1 = "2*x + 4 = 18"
    packs.append(
        SvaraPack(
            pack_id="tn_ta_algebra_09",
            title="TN SCERT வகுப்பு 9 கணிதம் — நேரியல் சமன்பாடு (2x + 4 = 18)",
            problem_statement="சமன்பாட்டைத் தீர்க்கவும்: 2*x + 4 = 18. x இன் மதிப்பைக் காண்க.",
            domain="algebra",
            locale=LocaleCode.TA,
            allowed_symbols=syms_t1,
            prose_givens={},
            initial_expression=expr_t1,
            initial_ast=parse_equation_to_ast(expr_t1, syms_t1),
            forbidden_answer_tokens=["7"],
        )
    )

    # 3. IBPS / SSC / CUET Bilingual Data Interpretation Multi-Header Table (Rural SHG Credit)
    di_csv = (
        "| District | FY2024_Lakhs | FY2025_Lakhs | Growth_Target_Pct |\n"
        "|---|---|---|---|\n"
        "| Madurai | 120 | 150 | 25% |\n"
        "| Varanasi | 200 | 260 | 30% |\n"
        "| Ranchi | 160 | 200 | 25% |"
    )
    di_table = compile_data_table(
        table_id="ibps_shg_di_01",
        title="IBPS / CUET Data Interpretation — Rural Women SHG Credit Disbursal (in ₹ Lakhs)",
        raw_table_text=di_csv,
        caption="Navigate cells with Arrow keys or touch to hear Row × Column headers. Compute percentage growth P for Madurai from FY2024 (B_24 = 120) to FY2025 (B_25 = 150).",
    )
    syms_di = ["P", "B_24", "B_25"]
    expr_di = "P = ((B_25 - B_24)/B_24)*100"
    packs.append(
        SvaraPack(
            pack_id="ibps_en_di_table",
            title="IBPS / CUET Quant DI — Rural SHG Loan Growth Table",
            problem_statement="From the Rural SHG Disbursal Table, Madurai disbursed B_24 = 120 Lakh in FY2024 and B_25 = 150 Lakh in FY2025. Substitute givens and find percentage growth P.",
            domain="data_table",
            locale=LocaleCode.EN,
            allowed_symbols=syms_di,
            prose_givens={"B_24": 120.0, "B_25": 150.0},
            initial_expression=expr_di,
            initial_ast=parse_equation_to_ast(expr_di, syms_di),
            data_table=di_table,
            forbidden_answer_tokens=["25"],
        )
    )

    # 4. NCERT Class 9 Hindi Ganit: Distributive Bracket Linear Equation
    syms_h2 = ["x"]
    expr_h2 = "3*(x + 2) = 21"
    packs.append(
        SvaraPack(
            pack_id="ncert_hi_algebra_09",
            title="NCERT कक्षा 9 गणित — कोष्ठक रैखिक समीकरण 3(x + 2) = 21",
            problem_statement="निम्नलिखित समीकरण को चरणबद्ध रूप से हल करें: 3*(x + 2) = 21",
            domain="algebra",
            locale=LocaleCode.HI,
            allowed_symbols=syms_h2,
            prose_givens={},
            initial_expression=expr_h2,
            initial_ast=parse_equation_to_ast(expr_h2, syms_h2),
            forbidden_answer_tokens=["5"],
        )
    )

    # 5. NCERT Class 9 Planar Triangle Angle-Sum Geometry
    prose_g1 = "In triangle ABC, angle_A = 65 and angle_B = 45. Using angle sum angle_A + angle_B + angle_C = 180, find angle_C."
    givens_g1 = extract_prose_givens(prose_g1)
    pixel_g1 = analyze_raster_topology_numpy(make_series_circuit_bitmap())  # Single closed polygon loop B1 = 1
    scene_g1 = verify_scene_3way_concordance(
        prose=givens_g1,
        pixel_summary=pixel_g1,
        vlm_scene=MSEGScene(
            problem_id="ncert_en_triangle_09",
            domain="planar_geometry",
            nodes=[
                SceneNode(id="A", kind="vertex", label="Vertex A (65 deg)"),
                SceneNode(id="B", kind="vertex", label="Vertex B (45 deg)"),
                SceneNode(id="C", kind="vertex", label="Vertex C (Unknown)"),
            ],
            edges=[
                SceneEdge(id="AB", kind="segment", u="A", v="B", symbol="AB"),
                SceneEdge(id="BC", kind="segment", u="B", v="C", symbol="BC"),
                SceneEdge(id="CA", kind="segment", u="C", v="A", symbol="CA"),
            ],
        ),
    )
    syms_g1 = ["angle_A", "angle_B", "angle_C"]
    expr_g1 = "angle_A + angle_B + angle_C = 180"
    packs.append(
        SvaraPack(
            pack_id="ncert_en_triangle_09",
            title="NCERT Class 9 Geometry — Triangle Angle-Sum Derivation",
            problem_statement=prose_g1,
            domain="planar_geometry",
            locale=LocaleCode.EN,
            allowed_symbols=syms_g1,
            prose_givens=givens_g1.symbols,
            initial_expression=expr_g1,
            initial_ast=parse_equation_to_ast(expr_g1, syms_g1),
            scene=scene_g1,
            forbidden_answer_tokens=["70"],
        )
    )

    # 6. TIER_2 Disclosed Ambiguity Demo Pack (VLM hallucinated series B1=1 on real parallel B1=2 scan!)
    hallucinated_vlm = MSEGScene(
        problem_id="tier2_ambiguous_scan_01",
        domain="dc_circuit",
        nodes=[
            SceneNode(id="N1", kind="junction", label="Node 1"),
            SceneNode(id="N2", kind="junction", label="Node 2"),
            SceneNode(id="N3", kind="junction", label="Node 3"),
            SceneNode(id="N4", kind="junction", label="Node 4"),
        ],
        edges=[
            SceneEdge(id="E1", kind="battery", u="N1", v="N2", symbol="V", numeric_value=12.0, unit="V"),
            SceneEdge(id="E2", kind="resistor", u="N2", v="N3", symbol="R_1", numeric_value=4.0, unit="ohm"),
            SceneEdge(id="E3", kind="resistor", u="N3", v="N4", symbol="R_2", numeric_value=6.0, unit="ohm"),
            SceneEdge(id="E4", kind="resistor", u="N4", v="N1", symbol="R_3", numeric_value=12.0, unit="ohm"),
        ],
    )
    tier2_scene = verify_scene_3way_concordance(prose=givens_c1, pixel_summary=pixel_c1, vlm_scene=hallucinated_vlm)
    packs.append(
        SvaraPack(
            pack_id="tier2_ambiguous_scan_01",
            title="[TIER-2 AMBIGUITY DEMO] Low-Contrast Smudged Circuit Scan",
            problem_statement=prose_c1,
            domain="dc_circuit",
            locale=LocaleCode.HI,
            allowed_symbols=syms_c1,
            prose_givens=givens_c1.symbols,
            initial_expression=expr_c1,
            initial_ast=parse_equation_to_ast(expr_c1, syms_c1),
            scene=tier2_scene,
            parallel_resistors=(6.0, 12.0),
            forbidden_answer_tokens=["4"],
        )
    )

    return packs


def get_bundled_pack_map() -> Dict[str, SvaraPack]:
    return {p.pack_id: p for p in build_bundled_curriculum_packs()}
