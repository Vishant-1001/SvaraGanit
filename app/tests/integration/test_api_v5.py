"""Sessions, offline sync, assessment lock, owner isolation, wipe, exports, import and database upgrade, through HTTP."""
import base64
import itertools
import json
import sqlite3
from pathlib import Path

import pytest

from svaraganit import schematics
from svaraganit.curriculum_packs import get_bundled_pack_map, item_as_pack, public_pack
from svaraganit.models import WorkspaceMode
from svaraganit.session import DerivationSession
from svaraganit.storage import SQLiteSessionStore

A, B = {"X-Svara-Owner": "a" * 40}, {"X-Svara-Owner": "b" * 40}
_n = itertools.count()


def sid():
    return f"t-{next(_n)}"


def offline(pack_id="tn_ta_algebra_09", mode="guided_practice", lines=("2*x = 14", "x = 7"), s_id=None, item=None):
    p = get_bundled_pack_map()[pack_id]
    p = item_as_pack(p, item) if item else p
    s_id = s_id or sid()
    s = DerivationSession(p, WorkspaceMode(mode), session_id=s_id, started_at="2026-12-23T10:00:00.000Z")
    for i, ln in enumerate(lines):
        s.withdraw_last(f"2026-12-23T10:01:0{i}.000Z") if ln == "undo" else s.commit_step(ln, committed_at=f"2026-12-23T10:01:0{i}.000Z")
    return s_id, {"pack": public_pack(p), "mode": mode, "status": "open", "scaffold_stage": 2, "steps": [
        {k: v for k, v in x.model_dump().items() if k in ("kind", "raw_expression", "assumed_branch_tag", "committed_at", "sha256_chain_hash")} for x in s.steps]}


def test_sync_new_append_replay_and_behind(client):
    i, body = offline(lines=("2*x = 14", "undo", "2*x = 14", "x = 7"))
    part = body | {"steps": body["steps"][:2]}
    assert client.put(f"/api/v5/sessions/{i}/sync", json=part, headers=A).json()["count"] == 2
    r = client.put(f"/api/v5/sessions/{i}/sync", json=body, headers=A).json()
    assert r["count"] == 5 and r["verdicts"][-1]["valid"] is True and r["final_sha256_hash"] == body["steps"][-1]["sha256_chain_hash"]
    assert client.put(f"/api/v5/sessions/{i}/sync", json=part, headers=A).json()["count"] == 5  # an old copy never deletes lines
    assert client.get(f"/api/v5/sessions/{i}", headers=A).json()["chain_valid"] is True


@pytest.mark.parametrize("change", [lambda s: s[1].update(raw_expression="2*x = 15"), lambda s: s[1].update(committed_at="2026-12-23T09:00:00.000Z"), lambda s: s.pop(1), lambda s: s.reverse(), lambda s: s[0].update(raw_expression="x = 7"), lambda s: s[2].update(kind="withdraw")])
def test_tampered_records_are_refused(client, change):
    i, body = offline()
    change(body["steps"])
    assert client.put(f"/api/v5/sessions/{i}/sync", json=body, headers=A).status_code == 409
    assert client.get(f"/api/v5/sessions/{i}", headers=A).status_code == 404


def test_history_mode_and_pack_cannot_be_rewritten(client):
    i, body = offline()
    client.put(f"/api/v5/sessions/{i}/sync", json=body, headers=A)
    _, other = offline(lines=("x + 2 = 9",), s_id=i)
    assert client.put(f"/api/v5/sessions/{i}/sync", json=other, headers=A).status_code == 409
    _, exam = offline(mode="exam_slate", s_id=i)
    assert client.put(f"/api/v5/sessions/{i}/sync", json=exam, headers=A).status_code == 409
    j, forged = offline()
    forged["pack"]["initial_expression"] = "x = 7"
    assert client.put(f"/api/v5/sessions/{j}/sync", json=forged, headers=A).status_code == 409


def test_transfer_syncs_without_verdicts_then_reviews(client):
    i, body = offline(mode="transfer_check", lines=("y/2 = 8", "y = 4"), item="transfer")
    r = client.put(f"/api/v5/sessions/{i}/sync", json=body, headers=A).json()
    assert [v["valid"] for v in r["verdicts"][1:]] == [None, None]
    assert client.get(f"/api/v5/sessions/{i}/review", headers=A).status_code == 403
    client.put(f"/api/v5/sessions/{i}/sync", json=body | {"status": "finished"}, headers=A)
    assert [s["valid"] for s in client.get(f"/api/v5/sessions/{i}/review", headers=A).json()["steps"]] == [True, False]


def test_assessment_lock_is_enforced_by_the_server(client):
    own = {"X-Svara-Owner": "c" * 40}
    practice, exam = sid(), sid()
    client.post("/api/v5/sessions", json={"session_id": practice, "pack_id": "tn_ta_algebra_09"}, headers=own)
    client.post("/api/v5/sessions", json={"session_id": exam, "pack_id": "tn_ta_algebra_09", "mode": "exam_slate"}, headers=own)
    assert client.post(f"/api/v5/sessions/{exam}/hint", headers=own).status_code == 403
    assert client.post(f"/api/v5/sessions/{practice}/hint", headers=own).status_code == 403  # no detour through another session
    assert client.post("/api/v5/import", json={"problem_text": "2x = 4"}, headers=own).status_code == 403
    assert client.post("/api/v5/intent", json={"utterance": "x equals 2", "locale": "en", "current_expression": "x = 2", "allowed_symbols": ["x"]}, headers=own).status_code == 403
    assert client.post(f"/api/v5/sessions/{exam}/steps", json={"utterance_or_expression": "x equals seven", "is_spoken_utterance": True}, headers=own).status_code == 403
    assert client.post(f"/api/v5/sessions/{exam}/stage", json={"scaffold_stage": 1}, headers=own).status_code == 403
    r = client.post(f"/api/v5/sessions/{exam}/steps", json={"utterance_or_expression": "x = 99"}, headers=own).json()["step"]
    assert r["is_mathematically_valid"] is None and r["misconception_code"] is None
    assert client.post("/api/v5/sessions", json={"session_id": exam, "pack_id": "tn_ta_algebra_09"}, headers=own).status_code == 409
    assert client.post(f"/api/v5/sessions/{exam}/finish", headers=own).json()["chain_valid"] is True
    assert client.post(f"/api/v5/sessions/{exam}/steps", json={"utterance_or_expression": "x = 7"}, headers=own).status_code == 409
    assert client.get(f"/api/v5/sessions/{exam}/review", headers=own).status_code == 403
    assert client.post(f"/api/v5/sessions/{practice}/hint", headers=own).status_code == 200


def test_owners_cannot_see_each_other(client):
    i = sid()
    client.post("/api/v5/sessions", json={"session_id": i, "pack_id": "tn_ta_algebra_09"}, headers=A)
    for h in (B, {}):
        assert client.get(f"/api/v5/sessions/{i}", headers=h).status_code == 404
        assert client.post(f"/api/v5/sessions/{i}/steps", json={"utterance_or_expression": "x = 7"}, headers=h).status_code == 404
        assert client.get(f"/api/v5/sessions/{i}/export/teacher.html", headers=h).status_code == 404
    assert i not in [s["session_id"] for s in client.get("/api/v5/sessions", headers=B).json()]
    assert client.get("/api/v5/sessions").status_code == 400
    assert client.get("/api/v5/sessions", headers={"X-Svara-Owner": "short"}).status_code == 400


def test_wipe_removes_only_that_owner(client):
    w, keep = {"X-Svara-Owner": "w" * 40}, sid()
    gone, body = offline()
    client.put(f"/api/v5/sessions/{gone}/sync", json=body, headers=w)
    client.post("/api/v5/sessions", json={"session_id": keep, "pack_id": "tn_ta_algebra_09"}, headers=A)
    assert client.delete("/api/v5/owner-data").status_code == 400
    assert client.delete("/api/v5/owner-data", headers=w).json() == {"deleted_sessions": 1}
    assert client.get(f"/api/v5/sessions/{gone}", headers=w).status_code == 404
    assert client.get(f"/api/v5/sessions/{keep}", headers=A).status_code == 200


def test_export_files(client):
    i, body = offline(lines=("2*x = 14", "x = 8"))
    client.put(f"/api/v5/sessions/{i}/sync", json=body, headers=A)
    html = client.get(f"/api/v5/sessions/{i}/export/teacher.html", headers=A)
    assert "attachment" in html.headers["content-disposition"] and "<math" in html.text and "Does not follow" in html.text
    for k in ("math.brf", "text.brf"):
        assert client.get(f"/api/v5/sessions/{i}/export/{k}", headers=A).content.isascii()
    rec = client.get(f"/api/v5/sessions/{i}/export/record.json", headers=A).json()
    assert rec["chain_valid"] and len(rec["steps"]) == 3
    assert client.get(f"/api/v5/sessions/{i}/export/..%2f..%2fapi.py", headers=A).status_code in (404, 422)


def test_import_every_format(client):
    post = lambda **k: client.post("/api/v5/import", json=k)  # noqa: E731
    assert post(problem_text="Solve 3(x+2) = 21 for x").json()["pack"]["initial_expression"] == "3*(x + 2) = 21"
    c = post(problem_text="V = 12 V. R_1 = 4 ohm in series with R_2 = 6 ohm and R_3 = 12 ohm in parallel", svg_text=schematics.series_parallel()).json()
    assert c["tier"] == "TIER_1_VERIFIED" and c["provenance"] == ["[OFFLINE-DETERMINISTIC]"]
    x = post(problem_text="V = 12 V. R_1 = 4 ohm, R_2 = 6 ohm, R_3 = 12 ohm", svg_text=schematics.crossing()).json()
    assert x["tier"] == "TIER_2_DISCLOSED_AMBIGUITY" and x["needs_first_line"] and len(x["alternatives"]) == 2
    t = post(table_text="D,FY24,FY25\nM,1,2\nR,3,4").json()
    assert t["needs_first_line"] and t["pack"]["data_table"]["column_headers"] == ["FY24", "FY25"]
    m = post(html_text="<p>Solve <script>evil()</script> this</p><math><mrow><mn>2</mn><mi>x</mi><mo>=</mo><mn>9</mn></mrow></math>").json()
    assert m["pack"]["initial_expression"] == "2*x = 9" and "evil" not in json.dumps(m)
    for bad, code in (({}, "EMPTY"), ({"image_base64": "zzz", "domain": "dc_circuit"}, "BAD_IMAGE"), ({"html_text": "<math><msqrt><mi>x</mi></msqrt></math>"}, "UNSUPPORTED_MATHML")):
        r = post(**bad)
        assert (r.status_code, r.json()["code"]) == (400, code)


def test_figure_needs_a_reading_or_a_teacher(client):
    i = sid()
    client.post("/api/v5/sessions", json={"session_id": i, "pack_id": "tier2_ambiguous_scan_01"}, headers=A)
    step = {"utterance_or_expression": "S = 4 + 12"}
    assert client.post(f"/api/v5/sessions/{i}/steps", json=step, headers=A).status_code == 400
    r = client.post(f"/api/v5/sessions/{i}/steps", json=step | {"assumed_branch_tag": "crossing_wires_separate"}, headers=A).json()
    assert r["step"]["assumed_branch_tag"] == "crossing_wires_separate"
    c = client.post(f"/api/v5/sessions/{i}/teacher-confirm", json={}, headers=A).json()
    assert c["human_confirmed"] and c["verification_tier"] == "TIER_2_DISCLOSED_AMBIGUITY"  # the machine's own finding stays visible
    assert client.post(f"/api/v5/sessions/{i}/steps", json={"utterance_or_expression": "S = 16"}, headers=A).json()["solved"]


def test_real_v5_0_database_upgrades_in_place(tmp_path):
    f = tmp_path / "old.sqlite3"
    db = sqlite3.connect(f)
    db.executescript((Path(__file__).parents[1] / "data" / "v5_0_database.sql").read_text(encoding="utf-8"))
    db.close()
    for _ in range(2):  # opening again must be harmless
        st = SQLiteSessionStore(f)
        assert st.schema_version == 3 and st.tasks_of("x") == []
        for s_id, n in (("old-practice", 3), ("old-exam", 2)):
            r = st.load_session_record(s_id)
            s = DerivationSession(r["pack"], r["mode"], r["audio_mode"], r["scaffold_stage"], r["steps"], s_id, r["status"])
            assert len(s.steps) == n and s.verify_exam_audit_chain()
        st.close()


def test_svara_files(client):
    p = client.get("/api/v5/packs").json()[1]
    blob = client.post("/api/v5/packs/write", json=p).content
    assert client.post("/api/v5/packs/read", json={"content_base64": base64.b64encode(blob).decode()}).json()["pack_id"] == p["pack_id"]
    assert client.post("/api/v5/packs/read", json={"content_base64": "AAAA"}).json()["code"] == "BAD_PACK"
