"""Teacher print page, Braille files, JSON record and .svara pack files."""

from __future__ import annotations

import gzip
import html
import json
import zlib
from typing import Dict

from .ast_engine import ast_to_mathml
from .braille import ast_to_nemeth_unicode_preview, text_to_bharati_braille_unicode, to_brf
from .models import SvaraPack, WorkspaceMode
from .session import DerivationSession, pack_digest

MODE_TITLE = {WorkspaceMode.EXAM_SLATE: "OFFLINE ASSESSMENT SLATE (hints, checks and AI locked)", WorkspaceMode.TRANSFER_CHECK: "UNASSISTED TRANSFER TASK", WorkspaceMode.GUIDED_PRACTICE: "GUIDED PRACTICE WORKSPACE"}
DISCLAIMER = "The hash chain shows whether this record was altered after it was written. It does not prove who wrote it. This is not an officially approved examination tool."


def teacher_html(s: DerivationSession) -> str:
    e = html.escape
    withdrawn = {x.step_index for x in s.steps if x.kind == "step"} - {x.step_index for x in s.active_steps()}
    rows = []
    for r in s.steps:
        if r.kind == "withdraw":
            state = "Withdrew the line above"
        elif r.step_index == 0:
            state = "Given"
        elif r.is_mathematically_valid is None:
            state = "Not checked by the system"
        else:
            state = "Follows correctly" if r.is_mathematically_valid else f"Does not follow ({e(r.misconception_code or '')})"
        if r.step_index in withdrawn:
            state += ". Withdrawn"
        body = "" if r.kind == "withdraw" else ast_to_mathml(r.ast)
        rows.append(f"<tr><th scope='row'>{r.step_index}</th><td>{body}</td><td><code>{e(r.raw_expression)}</code></td><td>{state}</td><td>{e(r.assumed_branch_tag or '')}</td><td>{e(r.committed_at or '')}</td></tr>")
    sc = s.pack.scene
    diagram = "" if not sc else f"<p><strong>Diagram:</strong> {e(sc.verification_tier.value)}{' (confirmed by a teacher)' if sc.human_confirmed else ''}. {e('; '.join(sc.discordance_reasons))}</p>"
    return (f"<!DOCTYPE html><html lang='{s.pack.locale.value}'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width'><title>{e(s.pack.title)}</title>"
            "<style>body{font:16px/1.5 system-ui,sans-serif;margin:2rem;color:#111;background:#fff}table{border-collapse:collapse;width:100%}th,td{border:1px solid #444;padding:.5rem;text-align:left;vertical-align:top}"
            "math{font-size:1.25em}code{overflow-wrap:anywhere}@media print{body{margin:0}tr{break-inside:avoid}}</style></head>"
            f"<body><h1>{e(s.pack.title)}</h1><p><strong>{MODE_TITLE[s.mode]}</strong> · {e(s.status)}</p><p>{e(s.pack.problem_statement)}</p>{diagram}"
            "<table><caption>Derivation, in order of entry</caption><thead><tr><th scope='col'>Line</th><th scope='col'>Mathematics</th><th scope='col'>As typed</th><th scope='col'>Check</th><th scope='col'>Diagram reading</th><th scope='col'>Time (UTC)</th></tr></thead>"
            f"<tbody>{''.join(rows)}</tbody></table><p><strong>Record intact:</strong> {'yes' if s.verify_exam_audit_chain() else 'NO'}. <strong>Final SHA-256:</strong> <code>{s.steps[-1].sha256_chain_hash}</code></p><p>{DISCLAIMER}</p></body></html>")


def nemeth_text(s: DerivationSession) -> str:
    return "\n".join(ast_to_nemeth_unicode_preview(x.ast) for x in s.active_steps())


def bharati_text(s: DerivationSession) -> str:
    return text_to_bharati_braille_unicode(f"{s.pack.title}\n{s.pack.problem_statement}")


def record_json(s: DerivationSession) -> dict:
    return {"format": "svaraganit-record", "version": 2, "session_id": s.session_id, "pack_id": s.pack.pack_id, "pack_sha256": pack_digest(s.pack), "mode": s.mode.value, "status": s.status,
            "chain_valid": s.verify_exam_audit_chain(), "note": DISCLAIMER,
            "steps": [r.model_dump(include={"step_index", "kind", "raw_expression", "assumed_branch_tag", "committed_at", "is_mathematically_valid", "misconception_code", "sha256_chain_hash", "hash_version", "provenance"}) for r in s.steps]}


def export_dual_submission(s: DerivationSession) -> Dict[str, str]:
    return {"teacher_print_html": teacher_html(s), "bharati_literary_braille": bharati_text(s), "nemeth_math_braille": nemeth_text(s), "final_sha256_hash": s.steps[-1].sha256_chain_hash or "",
            "workspace_mode": s.mode.value, "chain_valid": s.verify_exam_audit_chain()}  # type: ignore[dict-item]


def export_file(s: DerivationSession, kind: str) -> tuple[bytes, str, str]:
    """(content, media type, file name)"""
    if kind == "teacher.html":
        return teacher_html(s).encode(), "text/html; charset=utf-8", "teacher.html"
    if kind == "math.brf":
        return to_brf(nemeth_text(s)).encode("ascii"), "application/x-brf", "math.brf"
    if kind == "text.brf":
        return to_brf(bharati_text(s)).encode("ascii"), "application/x-brf", "text.brf"
    if kind == "record.json":
        return json.dumps(record_json(s), ensure_ascii=False, indent=2).encode(), "application/json", "record.json"
    raise KeyError(kind)


MAX_PACK = 2_000_000


def serialize_pack_gzip(pack: SvaraPack) -> bytes:
    return gzip.compress(pack.model_dump_json(exclude_defaults=True).encode("utf-8"), compresslevel=9, mtime=0)


def deserialize_pack_gzip(blob: bytes) -> SvaraPack:
    """Read a .svara file (v4 or v5) with a decompression limit, rebuilding the tree from text instead of trusting the stored one."""
    from .ast_engine import parse_equation_to_ast

    d = zlib.decompressobj(31)
    try:
        raw = d.decompress(blob, MAX_PACK + 1)
    except zlib.error as exc:
        raise ValueError("This is not a .svara file.") from exc
    if len(raw) > MAX_PACK:
        raise ValueError("The .svara file is too large.")
    pack = SvaraPack.model_validate(json.loads(raw.decode("utf-8")))
    pack.initial_ast = parse_equation_to_ast(pack.initial_expression, pack.allowed_symbols)
    return pack
