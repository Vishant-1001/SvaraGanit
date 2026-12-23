"""A wrong "verified" is the worst possible failure, so most of these are drawings that must NOT verify."""
import io
import re

import numpy as np
import pytest
from PIL import Image, ImageFilter

from svaraganit import schematics as S
from svaraganit.diagrams import ImageError, compile_diagram, image_from_bytes
from svaraganit.diagrams.svg_import import render_svg
from svaraganit.extractors import extract_prose_givens as G
from svaraganit.models import MSEGScene

SP = "V = 12 V. R_1 = 4 ohm in series with R_2 = 6 ohm and R_3 = 12 ohm in parallel"
TRI = "triangle ABC, angle_A = 65 and angle_B = 45"


def raster(svg, f=None):
    g, _ = render_svg(re.sub(r"<text.*?</text>", "", svg))
    im = Image.fromarray((g * 255).astype("uint8"))
    b = io.BytesIO()
    (f(im) if f else im).save(b, "PNG")
    return image_from_bytes(b.getvalue())


def tier(r):
    return r.scene.verification_tier.value[:6]


def noise(i):
    return Image.fromarray(np.clip(np.asarray(i).astype(float) + np.random.default_rng(1).normal(0, 25, (i.height, i.width)), 0, 255).astype("uint8"))


@pytest.mark.parametrize("f", [None, lambda i: Image.eval(i, lambda v: 255 - v), lambda i: i.resize((i.width // 2, i.height // 2), Image.LANCZOS), lambda i: i.filter(ImageFilter.GaussianBlur(1.2)), noise])
def test_real_pixels_verify(f):
    r = compile_diagram("x", "dc_circuit", G(SP), gray=raster(S.series_parallel(), f))
    assert tier(r) == "TIER_1" and r.equations[0] == "1/R_p = 1/R_2 + 1/R_3"


def test_vector_and_other_shapes_verify():
    assert tier(compile_diagram("x", "dc_circuit", G(SP), svg=S.series_parallel())) == "TIER_1"
    assert tier(compile_diagram("x", "dc_circuit", G("V = 10 V, R_1 = 2, R_2 = 3 and R_3 = 6 in parallel"), gray=raster(S.parallel(("R1", "R2", "R3"))))) == "TIER_1"
    assert tier(compile_diagram("x", "planar_geometry", G(TRI), gray=raster(S.triangle()))) == "TIER_1"


@pytest.mark.parametrize("svg,prose", [
    (S.series_parallel(), "V = 12 V. R_1 = 4, R_2 = 6 and R_3 = 12 in series"), (S.series_parallel(), "V = 12 V. R_1 = 4, R_2 = 6, R_3 = 12"), (S.series(), "V = 10 V, R_1 = 2 and R_2 = 3 in parallel"), (S.crossing(), "V = 10 V, R_1 = 2, R_2 = 3, R_3 = 6")])
def test_conflicts_and_gaps_are_disclosed(svg, prose):
    assert tier(compile_diagram("x", "dc_circuit", G(prose), gray=raster(svg))) == "TIER_2"


def test_swapped_labels_and_values_do_not_verify():
    assert tier(compile_diagram("x", "dc_circuit", G(SP), svg=S.series_parallel(("R2", "R1", "R3")))) == "TIER_2"
    assert tier(compile_diagram("x", "dc_circuit", G(SP), svg=S.series_parallel(("R1 = 5 ohm", "R2", "R3")))) == "TIER_2"


@pytest.mark.parametrize("f", [lambda i: i.filter(ImageFilter.GaussianBlur(9)), lambda i: Image.eval(i, lambda v: 220 + int(v * 35 / 255)), lambda i: i.rotate(2, fillcolor=255, expand=True)])
def test_poor_scans_abstain(f):
    assert tier(compile_diagram("x", "dc_circuit", G(SP), gray=raster(S.series_parallel(), f))) == "TIER_3"


def test_same_cycle_rank_is_not_enough():
    """Two parallel resistors, and one resistor beside a bare wire, have equal cycle rank. Only one is safe to accept."""
    from svaraganit.curriculum_packs import make_series_parallel_circuit_bitmap

    assert tier(compile_diagram("x", "dc_circuit", G(SP), gray=make_series_parallel_circuit_bitmap())) == "TIER_3"
    assert tier(compile_diagram("x", "dc_circuit", G("V = 10 V"), svg=S.bridge())) == "TIER_3"


def test_not_triangles_abstain():
    quad = S.Figure(500, 300, "q").wire((50, 50), (400, 50), (400, 250), (50, 250), (50, 50)).svg()
    assert tier(compile_diagram("x", "planar_geometry", G(TRI), gray=raster(quad))) == "TIER_3"
    assert tier(compile_diagram("x", "planar_geometry", G("triangle ABC angle_A = 100, angle_B = 90"), svg=S.triangle())) == "TIER_3"


def test_ai_reading_can_only_lower_the_tier():
    good = compile_diagram("x", "dc_circuit", G(SP), svg=S.series_parallel()).scene
    wrong = good.model_copy(deep=True)
    wrong.edges[1].u, wrong.edges[1].v = "N0", "N1"
    assert tier(compile_diagram("x", "dc_circuit", G(SP), svg=S.series_parallel(), proposal=good)) == "TIER_1"
    assert tier(compile_diagram("x", "dc_circuit", G(SP), svg=S.series_parallel(), proposal=wrong)) == "TIER_2"
    assert tier(compile_diagram("x", "dc_circuit", G(SP), gray=np.zeros((50, 50)), proposal=good)) == "TIER_3"
    assert isinstance(good, MSEGScene)


@pytest.mark.parametrize("svg", ["<!DOCTYPE svg><svg/>", '<svg><script>1</script></svg>', '<svg><path d="M0 0 C 1 1 2 2 3 3" stroke="black"/></svg>', "not xml", '<!DOCTYPE a [<!ENTITY b "c">]><svg>&b;</svg>'])
def test_unsafe_or_unsupported_svg_is_refused(svg):
    with pytest.raises(ImageError):
        compile_diagram("x", "dc_circuit", G(SP), svg=svg)
