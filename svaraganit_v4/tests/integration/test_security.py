import re

import pytest


def test_headers_and_no_inline_code(client):
    r = client.get("/")
    assert "script-src 'self'" in r.headers["content-security-policy"] and "unsafe" not in r.headers["content-security-policy"]
    assert r.headers["x-content-type-options"] == "nosniff"
    assert not re.search(r"<script(?![^>]*src=)|<style|\son\w+=|\sstyle=", r.text)
    assert client.get("/api/v5/packs").headers["cache-control"] == "no-store"


def test_oversized_body(client):
    assert client.post("/api/v5/import", content=b"x" * (6 * 1024 * 1024 + 1)).status_code == 413


@pytest.mark.parametrize("path", ["/static/../api.py", "/static/%2e%2e/api.py", "/static/..%5capi.py", "/static/%2e%2e%2fapi.py"])
def test_no_path_traversal(client, path):
    r = client.get(path)
    assert r.status_code == 404 and "fastapi" not in r.text


def test_errors_do_not_reveal_internals(client, monkeypatch):
    from svaraganit import api

    monkeypatch.setattr(api, "build_bundled_curriculum_packs", lambda: 1 / 0)
    r = client.get("/api/v5/packs")
    assert r.status_code == 500 and not re.search(r"Traceback|ZeroDivision|\.py|[A-Z]:\\", r.text)


def test_validation_errors_do_not_echo_input(client):
    r = client.post("/api/v5/sessions", json={"session_id": "../../secret value", "pack_id": "x"})
    assert r.status_code == 422 and "secret value" not in r.text


def test_answers_never_reach_the_client(client):
    assert "forbidden_answer" not in client.get("/api/v5/packs").text + client.get("/static/data/packs.json").text


def test_service_worker_lists_every_file(client):
    sw = client.get("/sw.js").text
    assert "__" not in sw and "/api/" not in re.search(r"FILES = (\[.*?\])", sw).group(1)
    for f in re.findall(r'"(/[^"]*)"', re.search(r"FILES = (\[.*?\])", sw).group(1)):
        assert client.get(f).status_code == 200, f


def test_script_in_problem_text_is_escaped_in_export(client):
    client.post("/api/v5/sessions", json={"session_id": "xss-1", "pack_id": "x", "title": "<script>alert(1)</script>", "locale": "en", "allowed_symbols": ["x"], "initial_expression": "x = 1", "problem_statement": "<img src=x onerror=alert(1)>"})
    h = client.get("/api/v5/sessions/xss-1/export/teacher.html").text
    assert "<script>" not in h and "<img" not in h
