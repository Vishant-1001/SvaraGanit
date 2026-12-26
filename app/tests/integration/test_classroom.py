"""Teacher sends, student solves, teacher comments. Two or more people who must not see each other's data."""
import json

import pytest

from svaraganit.chemistry import ChemistryError, Reaction
from svaraganit.models import ScaffoldStage, SvaraPack, WorkspaceMode
from svaraganit.session import DerivationSession

T, OTHER, A, B = ({"X-Svara-Owner": c * 48} for c in "abcd")


@pytest.fixture(autouse=True)
def product(monkeypatch):
    monkeypatch.delenv("SVARA_LAB")


def make(client, question="Solve 2x + 3 = 11", kind="equation", **kw):
    return client.post("/api/v5/class/tasks", json={"kind": kind, "question": question, **kw}, headers=T)


def solve(client, code, steps, sid="s-1"):
    pack = SvaraPack.model_validate(client.get(f"/api/v5/class/tasks/{code}").json()["task"])
    s = DerivationSession(pack, WorkspaceMode.GUIDED_PRACTICE, scaffold_stage=ScaffoldStage.INDEPENDENT, session_id=sid)
    for x in steps:
        s.withdraw_last() if x is None else s.commit_step(x)
    return {"session_id": sid, "name": "Asha", "lines": [{"kind": x.kind, "raw_expression": x.raw_expression, "committed_at": x.committed_at, "sha256_chain_hash": x.sha256_chain_hash} for x in s.steps]}


def test_question_to_comment_and_back(client):
    code = make(client).json()["code"]
    spoken = f"{code[:4]}-{code[4:]} ".lower()
    work = solve(client, spoken, ["2x = 14", None, "2x = 8", "x = 4"])
    sent = client.put(f"/api/v5/class/tasks/{spoken}/work", json=work, headers=A)
    assert sent.status_code == 200 and sent.json()["solved"] is True
    got = client.get(f"/api/v5/class/tasks/{code}/work", headers=T).json()
    w = got["work"][0]
    assert w["name"] == "Asha" and [x["valid"] for x in w["lines"]] == [None, False, None, True, True] and w["lines"][1]["removed"]
    assert client.put(f"/api/v5/class/work/{w['id']}/comment", json={"line": 3, "text": " Good \n step "}, headers=T).json()["text"] == "Good step"
    assert [(c["session_id"], c["line"], c["text"]) for c in client.get("/api/v5/class/comments", headers=A).json()] == [("s-1", 3, "Good step")]
    client.put(f"/api/v5/class/tasks/{code}/work", json=work, headers=A)  # sending again keeps the comment
    again = client.get(f"/api/v5/class/tasks/{code}/work", headers=T).json()["work"]
    assert len(again) == 1 and again[0]["comments"][0]["text"] == "Good step"
    client.put(f"/api/v5/class/work/{w['id']}/comment", json={"line": 3, "text": ""}, headers=T)
    assert client.get("/api/v5/class/comments", headers=A).json() == []


def test_people_cannot_see_each_other(client):
    code = make(client).json()["code"]
    client.put(f"/api/v5/class/tasks/{code}/work", json=solve(client, code, ["x = 4"]), headers=A)
    wid = client.get(f"/api/v5/class/tasks/{code}/work", headers=T).json()["work"][0]["id"]
    for who in (OTHER, A, B):
        assert client.get(f"/api/v5/class/tasks/{code}/work", headers=who).status_code == 404
        assert client.delete(f"/api/v5/class/tasks/{code}", headers=who).status_code == 404
        assert client.put(f"/api/v5/class/work/{wid}/comment", json={"line": 0, "text": "x"}, headers=who).status_code == 404
        assert code not in client.get("/api/v5/class/tasks", headers=who).text
    client.put(f"/api/v5/class/work/{wid}/comment", json={"line": -1, "text": "private"}, headers=T)
    assert "private" not in client.get("/api/v5/class/comments", headers=B).text
    public = client.get(f"/api/v5/class/tasks/{code}").text
    assert "Asha" not in public and "teacher" not in public and "forbidden" not in public
    assert client.get("/api/v5/class/tasks").status_code == 400


def test_the_server_judges_the_work_itself(client):
    code = make(client).json()["code"]
    w = solve(client, code, ["2x = 8"])
    forged = json.loads(json.dumps(w))
    forged["lines"][1]["raw_expression"] = "2*x = 9"
    assert client.put(f"/api/v5/class/tasks/{code}/work", json=forged, headers=A).status_code == 409
    other = make(client, "Solve 5x = 10").json()["code"]
    assert client.put(f"/api/v5/class/tasks/{other}/work", json=w, headers=A).status_code == 409
    assert client.put(f"/api/v5/class/tasks/{code}/work", json=w, headers=A).status_code == 200
    changed = solve(client, code, ["x = 4"])  # same session id, different history
    assert client.put(f"/api/v5/class/tasks/{code}/work", json=changed, headers=A).status_code == 409


@pytest.mark.parametrize("q,code", [("Solve x + y = 4", "TWO_UNKNOWNS"), ("x^2 = 4", "NOT_LINEAR"), ("Explain why", "NO_EQUATION")])
def test_unfinishable_questions_are_refused_before_a_student_gets_them(client, q, code):
    assert make(client, q).json()["code"] == code


def test_reaction_goes_there_and_back(client):
    code = make(client, "2H₂ + O₂ → 2H₂O", "reaction").json()["code"]
    sent = client.get(f"/api/v5/class/tasks/{code}")
    assert sent.json()["task"]["reaction"] == "H2 + O2 -> H2O" and "2H2" not in sent.text  # the answer is not given away
    line = lambda n: {"committed_at": "2026-12-26T10:00:00.000Z", "numbers": n}  # noqa: E731
    r = client.put(f"/api/v5/class/tasks/{code}/work", json={"session_id": "c1", "name": "Ravi", "lines": [line([1, 1, 1]), line([4, 2, 4]), line([2, 1, 2])]}, headers=B)
    assert r.json()["solved"] is True
    w = client.get(f"/api/v5/class/tasks/{code}/work", headers=T).json()["work"][0]
    assert [x["state"] for x in w["lines"]] == ["unbalanced", "not_lowest", "balanced"] and w["lines"][2]["expression"] == "2H2 + O2 -> 2H2O"
    assert client.put(f"/api/v5/class/tasks/{code}/work", json={"session_id": "c2", "name": "R", "lines": [line([0, 1, 1])]}, headers=B).json()["code"] == "CHEM_NUMBER"


def test_deleting_and_wiping_remove_everything(client):
    code = make(client).json()["code"]
    client.put(f"/api/v5/class/tasks/{code}/work", json=solve(client, code, ["x = 4"]), headers=A)
    client.delete("/api/v5/owner-data", headers=A)
    assert client.get(f"/api/v5/class/tasks/{code}/work", headers=T).json()["work"] == []
    client.delete("/api/v5/owner-data", headers=T)
    assert client.get(f"/api/v5/class/tasks/{code}").status_code == 404


@pytest.mark.parametrize("text,answer", [("H2 + O2 = H2O", [2, 1, 2]), ("Fe + O2 -> Fe2O3", [4, 3, 2]), ("Al(OH)3 + H2SO4 -> Al2(SO4)3 + H2O", [2, 3, 1, 6]), ("KMnO4 + HCl -> KCl + MnCl2 + H2O + Cl2", [2, 16, 2, 2, 8, 5]),
                                         ("C3H8 + O2 -> CO2 + H2O", [1, 5, 3, 4]), ("CaCO3(s) -> CaO(s) + CO2(g)", [1, 1, 1])])
def test_known_reactions(text, answer):
    r = Reaction(text)
    assert r.answer == answer and r.state(answer) == "balanced"


@pytest.mark.parametrize("text,code", [("H2 + O2", "CHEM_ARROW"), ("H2 + -> H2O", "CHEM_EMPTY"), ("Hx + O2 -> H2O", "CHEM_ELEMENT"), ("h2 + O2 -> H2O", "CHEM_SYNTAX"), ("H2 -> O2", "CHEM_NOT_BALANCEABLE"),
                                       ("Ca(OH -> CaO", "CHEM_SYNTAX"), ("()2 -> H", "CHEM_SYNTAX"), ("H2O2 + H2 + O2 -> H2O", "CHEM_NOT_BALANCEABLE"), ("H0 -> H2", "CHEM_SYNTAX")])
def test_bad_reactions(text, code):
    with pytest.raises(ChemistryError) as e:
        Reaction(text)
    assert e.value.code == code
