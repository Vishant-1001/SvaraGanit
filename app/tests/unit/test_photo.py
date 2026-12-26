"""A misread character must reach the learner as a question, never as a fact."""
import io

import pytest
from PIL import Image

from svaraganit.diagrams import ImageError
from svaraganit.genai_gateway import GenAIError
from svaraganit.photo import combine, compare, prepare


def doubts(a, b):
    return [s.options for s in compare(a, b) if s.options]


def q(*texts, figure=False):
    return {"questions": [{"number": str(i + 1), "text": t, "needs_figure": figure} for i, t in enumerate(texts)]}


@pytest.mark.parametrize("a,b,want", [
    ("Solve 2x + 6 = 18", "Solve 2x + 8 = 18", [["6", "8"]]),
    ("Solve 2x + 6 = 18", "Solve 2x - 6 = 18", [["+", "-"]]),
    ("Solve 2x + 6 = 18", "Solve 2x + 6 = 1.8", [["18", "1.8"]]),
    ("Solve x = 3", "Solve X = 3", [["x", "X"]]),
    ("5 more than x", "5 less than x", [["more", "less"]]),
    ("Find x + 3 = 9 now", "Find x + 3 = now", [["9", ""]]),
    ("हल करें: 3x + 7 = 28", "हल करें: 3x + 1 = 28", [["7", "1"]]),
    ("தீர்க்க: 4y = 20", "தீர்க்க: 9y = 20", [["4", "9"]]),
    ("x^2 = 9", "x2 = 9", [["^", ""]]),
])
def test_every_real_difference_is_raised(a, b, want):
    assert doubts(a, b) == want


@pytest.mark.parametrize("a,b", [("Solve: 2x+6 = 18.", "Solve 2 x + 6 = 18"), ("3 × 4 − 1 = x", "3*4 - 1 = x"), ("हल करें : ३x = ६", "हल करें: 3x = 6।"), ("a well-known rule, x = 1", "a well known rule x = 1"), ("x² = 9", "x^2 = 9")])
def test_layout_is_not_a_difference(a, b):
    assert doubts(a, b) == []


def test_agreed_text_is_kept_exactly():
    a = "A shop sells 12 pens for ₹ 60. Find the cost, x, of one."
    assert "".join(s.text for s in compare(a, a)) == a
    segs = compare("Solve 2x + 6 = 18.", "Solve 2x + 8 = 18.")
    assert "".join(s.text or s.options[1] for s in segs) == "Solve 2x + 8 = 18."


def test_questions_are_paired_by_content_not_position():
    r = combine(q("Solve x + 1 = 5", "Find y if 3y = 12"), q("Find y if 3y = 12", "Solve x + 1 = 6"), "en")
    assert [x.status for x in r.questions] == ["doubts", "agreed"]


def test_seen_once_or_very_different_is_unclear():
    assert combine(q("Solve x + 1 = 5"), q(), "en").questions[0].status == "unclear"
    r = combine(q("one 1 two 2 three 3 four 4 five 5 six 6 seven 7 eight 8"), q("one 9 two 9 three 9 four 9 five 9 six 9 seven 9 eight 8"), "en")
    assert r.questions[0].status == "unclear"
    assert combine(q(), q("Solve x = 1 + 2"), "en").issues == ["ONE_READING_ONLY", "NO_QUESTION_FOUND"]


def test_a_character_neither_reading_could_see_is_never_hidden():
    assert combine(q("Solve 2x + [?] = 18"), q("Solve 2x + [?] = 18"), "en").questions[0].status == "unclear"


def test_language_and_figure():
    r = combine(q("हल करें: 3x = 6", figure=True), q("हल करें: 3x = 6"), "en").questions[0]
    assert r.locale == "hi" and r.needs_figure


@pytest.mark.parametrize("bad", [{}, {"questions": "x"}, []])
def test_malformed_replies_are_refused(bad):
    with pytest.raises(GenAIError):
        combine(bad, q("a"), "en")


def test_photo_details_are_removed_and_the_two_images_differ():
    im, buf = Image.new("RGB", (3000, 2000), "white"), io.BytesIO()
    ex = im.getexif()
    ex[0x010F] = "SecretCamera"
    im.save(buf, "JPEG", exif=ex)
    one, two = prepare(buf.getvalue())
    assert b"SecretCamera" in buf.getvalue() and b"SecretCamera" not in one + two and one != two
    assert max(Image.open(io.BytesIO(one)).size) == 1600
    with pytest.raises(ImageError):
        prepare(b"not an image")


@pytest.mark.parametrize("one,two,want", [
    ("Solve 2x + 6 = 18", "Solve 2x + 6 = 18", "right"), ("Solve 2x + 8 = 18", "Solve 2x + 8 = 18", "silent_error"), ("Solve 2x + 6 = 18", "Solve 2x + 8 = 18", "asked"),
    ("Solve 2x + 3 = 18", "Solve 2x + 8 = 18", "asked_wrong"), ("Solve 2x + [?] = 18", "Solve 2x + 6 = 18", "refused"), ("Name three rivers of India", "Name three rivers of India", "missed")])
def test_scoring_separates_silent_errors_from_ones_the_learner_is_asked_about(one, two, want):
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parents[2] / "scripts"))
    from photobench import outcome
    assert outcome("Solve 2x + 6 = 18", combine(q(one), q(two), "en").questions) == want


@pytest.mark.parametrize("third,votes", [("Solve 2x + 6 = 18", [2, 1]), ("Solve 2x + 8 = 18", [1, 2]), ("Solve 2x + 5 = 18", [])])
def test_a_third_reading_adds_evidence_but_never_removes_the_question(third, votes):
    from svaraganit.photo import add_votes
    r = add_votes(combine(q("Solve 2x + 6 = 18"), q("Solve 2x + 8 = 18"), "en"), q(third)).questions[0]
    spot = next(s for s in r.segments if s.options)
    assert spot.votes == votes and spot.options == ["6", "8"] and r.status == "doubts"
