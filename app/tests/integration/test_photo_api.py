"""The photo endpoint: consent, assessment lock and honest failure."""
import base64
import io

from PIL import Image

buf = io.BytesIO()
Image.new("RGB", (40, 40), "white").save(buf, "PNG")
BODY = {"image_base64": base64.b64encode(buf.getvalue()).decode(), "locale": "en", "send_to_google": True}


def test_nothing_is_read_without_agreement(client):
    for body in ({**BODY, "send_to_google": False}, {k: v for k, v in BODY.items() if k != "send_to_google"}):
        assert client.post("/api/v5/photo", json=body).status_code == 422


def test_without_a_key_the_learner_is_told(client):
    r = client.post("/api/v5/photo", json=BODY)
    assert r.status_code == 503 and r.json()["code"] == "NO_AI"


def test_photos_are_refused_during_an_assessment_and_bad_files_always(client):
    own = {"X-Svara-Owner": "photo-owner-token-0123456789abcdef"}
    r = client.post("/api/v5/sessions", json={"session_id": "photo-exam-0001", "pack_id": "tn_ta_algebra_09", "mode": "exam_slate"}, headers=own)
    assert r.status_code in (200, 201), r.text
    assert client.post("/api/v5/photo", json=BODY, headers=own).status_code == 403
    assert client.post("/api/v5/photo", json={**BODY, "image_base64": "bm90IGFuIGltYWdl"}).json()["code"] == "BAD_IMAGE"
