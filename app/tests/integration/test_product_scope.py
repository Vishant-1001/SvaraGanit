"""What the product does by default, with the earlier features switched off."""
import pytest


@pytest.fixture(autouse=True)
def product(monkeypatch):
    monkeypatch.delenv("SVARA_LAB")


@pytest.mark.parametrize("method,path", [("post", "/api/v4/sessions"), ("post", "/api/v5/concordance/verify"), ("post", "/api/v5/compile"), ("post", "/api/v5/tables/operation"), ("post", "/api/v5/packs/read"), ("get", "/api/v5/acr"), ("get", "/api/v5/sessions/a/export"), ("post", "/api/v5/sessions/a/teacher-confirm")])
def test_removed_features_are_not_served(client, method, path):
    r = getattr(client, method)(path)
    assert r.status_code == 404 and r.json()["code"] == "NOT_IN_PRODUCT"


@pytest.mark.parametrize("extra", [{"table_text": "a,b\n1,2"}, {"svg_text": "<svg/>"}, {"html_text": "<p>x</p>"}, {"domain": "dc_circuit"}])
def test_only_text_is_imported(client, extra):
    assert client.post("/api/v5/import", json={"problem_text": "2x = 4", **extra}).json()["code"] == "NOT_IN_PRODUCT"


@pytest.mark.parametrize("text,code", [("Solve x + y = 10 and x - y = 4", "TWO_UNKNOWNS"), ("x^2 - 5x + 6 = 0", "NOT_LINEAR"), ("2x + 1 = 2x + 3", "NO_SINGLE_ANSWER"), ("x/(x-1) = 1/(x-1)", "NO_SINGLE_ANSWER")])
def test_questions_it_cannot_finish_are_refused(client, text, code):
    assert client.post("/api/v5/import", json={"problem_text": text}).json()["code"] == code


@pytest.mark.parametrize("text,first", [("If 3x − 5 = 16, find x.", "3*x - 5 = 16"), ("(x+2)^2 = x^2 + 16", "(x + 2)^2 = x^2 + 16"), ("V = I*R. I = 2, V = 10", "V = I*R"), ("यदि 4y - 3 = 9 तो y ज्ञात करें", "4*y - 3 = 9")])
def test_questions_it_can_finish_are_read(client, text, first):
    assert client.post("/api/v5/import", json={"problem_text": text}).json()["pack"]["initial_expression"] == first


def test_eighteen_problems_six_skills_three_languages(client):
    p = client.get("/api/v5/packs").json()
    assert len(p) == 18 and {x["domain"] for x in p} == {"algebra"} and {x["locale"] for x in p} == {"hi", "ta", "en"}
