"""FastAPI service: /api/v4 (kept compatible), /api/v5, and the static web app."""

from __future__ import annotations

import base64
import hashlib
import json
import logging
import os
import re
import sqlite3
import threading
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Dict, List, Literal, Optional

from fastapi import Depends, FastAPI, Header, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import __version__
from .accessibility_and_exam import render_accessible_disclosure_html
from .acr import generate_is17802_acr_report
from .ast_engine import UnsafeExpressionError, parse_equation_to_ast
from .chemistry import ChemistryError, Reaction
from .classroom import MAX_HANDINS, MAX_TASKS, CommentRequest, HandInRequest, TaskRequest, check_equation, check_reaction, new_code
from .compiler import CompileError, CompileResult, ImportRequest, compile_import
from .concordance import verify_scene_3way_concordance, verify_scene_v5
from .curriculum_packs import build_bundled_curriculum_packs, get_bundled_pack_map, item_as_pack, public_pack
from .diagrams import ImageError, compile_diagram
from .exports import deserialize_pack_gzip, export_file, serialize_pack_gzip
from .extractors import extract_prose_givens
from .genai_gateway import LIVE, OFFLINE, GenAIError, GenAIGateway
from .models import (ASTIntent, AudioOutputMode, DataTableSpec, DomainKind, IntentAction, IS17802ConformanceReport, LocaleCode, MSEGScene, PixelTopologySummary, ProseGivens, ScaffoldStage, SvaraPack,
                     WorkspaceMode)
from .pedagogy import advance_guidance_fading_stage, normalize_vernacular_math_utterance
from .problems import product_problems
from .photo import PhotoResult, read_photo
from .session import LOCKED_MODES, DerivationSession, ExamModeLockError, SessionStateError, pack_digest
from .speech import OutOfSymbolTableError, readback
from .storage import SQLiteSessionStore
from .tables import TableError, compile_data_table, table_operation

log = logging.getLogger("svaraganit")
STATIC_DIR = Path(__file__).resolve().parent / "static"
DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / "svaraganit_sessions.sqlite3"
MAX_BODY = 6 * 1024 * 1024
_CSP = ("default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data: blob:; connect-src 'self'; object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'")

_STORE: Optional[SQLiteSessionStore] = None
_STORE_LOCK, _WRITE_LOCK = threading.Lock(), threading.RLock()
_GENAI = GenAIGateway()


def store() -> SQLiteSessionStore:
    global _STORE
    with _STORE_LOCK:
        if _STORE is None:
            _STORE = SQLiteSessionStore(os.environ.get("SVARA_DB_PATH") or DEFAULT_DB_PATH)
        return _STORE


@asynccontextmanager
async def _lifespan(_: FastAPI):
    store()
    yield


app = FastAPI(title="SvaraGanit API", version=__version__, description="Accessible multi-step mathematics workspace. Assessment features are not an approved examination system.", lifespan=_lifespan)


class BodyLimit:
    """Reject oversized requests by counted bytes, so a missing or false Content-Length does not help."""

    def __init__(self, inner: Any) -> None:
        self.inner = inner

    async def __call__(self, scope: Any, receive: Any, send: Any) -> None:
        if scope["type"] != "http":
            return await self.inner(scope, receive, send)
        chunks, size, more = [], 0, scope["method"] in ("POST", "PUT", "PATCH", "DELETE")
        while more:
            msg = await receive()
            if msg["type"] != "http.request":
                return
            size += len(msg.get("body", b""))
            if size > MAX_BODY:
                return await JSONResponse({"detail": "The request is too large.", "code": "TOO_LARGE"}, 413)(scope, receive, send)
            chunks.append(msg.get("body", b""))
            more = msg.get("more_body", False)
        body, sent = b"".join(chunks), False

        async def replay() -> Any:
            nonlocal sent
            if not sent:
                sent = True
                return {"type": "http.request", "body": body, "more_body": False}
            return await receive()

        await self.inner(scope, replay, send)


app.add_middleware(BodyLimit)


# Earlier features kept for reference and their tests. They are outside the product: see docs/SVARAGANIT_FINAL_PRODUCT_STRATEGY.md.
_LAB = re.compile(r"^/api/(v4/|v5/(concordance/|compile$|tables/|packs/|acr$|sessions/[^/]+/(teacher-confirm|export)))")


def lab_on() -> bool:
    return os.environ.get("SVARA_LAB") == "1"


@app.middleware("http")
async def product_scope(request: Request, call_next: Any) -> Response:
    if _LAB.match(request.url.path) and not lab_on():
        return _err(404, "This feature is not part of SvaraGanit.", "NOT_IN_PRODUCT")
    return await call_next(request)


@app.middleware("http")
async def security_headers(request: Request, call_next: Any) -> Response:
    resp = await call_next(request)
    h = resp.headers
    h["X-Content-Type-Options"] = "nosniff"
    h["Referrer-Policy"] = "no-referrer"
    h["Permissions-Policy"] = "microphone=(self), camera=(), geolocation=()"
    if request.url.path not in ("/docs", "/redoc"):  # the interactive API docs load their own assets
        h["Content-Security-Policy"] = _CSP
    if request.url.path.startswith("/api/"):
        h["Cache-Control"] = "no-store"
    elif request.url.path == "/" or request.url.path.endswith((".js", ".css", ".json")):
        h["Cache-Control"] = "no-cache"
    return resp


def _err(status: int, detail: str, code: str, extra: str = "") -> JSONResponse:
    return JSONResponse({"detail": detail, "code": code, **({"symbol": extra} if extra else {})}, status)


@app.exception_handler(OutOfSymbolTableError)
async def _h1(_: Request, e: OutOfSymbolTableError) -> JSONResponse:
    return _err(422, str(e), e.code, e.detail)


@app.exception_handler(ExamModeLockError)
async def _h2(_: Request, e: ExamModeLockError) -> JSONResponse:
    return _err(403, str(e), "MODE_LOCKED")


@app.exception_handler(SessionStateError)
async def _h3(_: Request, e: SessionStateError) -> JSONResponse:
    return _err(409, str(e), "STATE")


@app.exception_handler(sqlite3.IntegrityError)
async def _h4(_: Request, e: sqlite3.IntegrityError) -> JSONResponse:
    return _err(409, "Another tab or device changed this session. Reload it.", "CONFLICT")


async def _h5(_: Request, e: Exception) -> JSONResponse:
    return _err(400, str(e), getattr(e, "code", "BAD_REQUEST"), getattr(e, "detail", ""))


for _exc in (UnsafeExpressionError, CompileError, ImageError, TableError, ChemistryError):
    app.add_exception_handler(_exc, _h5)


@app.exception_handler(RequestValidationError)
async def _h6(_: Request, e: RequestValidationError) -> JSONResponse:
    # field names and reasons only: the submitted values are not echoed or logged
    return JSONResponse({"detail": [{"loc": list(x["loc"]), "msg": x["msg"], "type": x["type"]} for x in e.errors()], "code": "VALIDATION"}, 422)


@app.exception_handler(Exception)
async def _h7(request: Request, e: Exception) -> JSONResponse:
    log.error("unhandled %s at %s", type(e).__name__, request.url.path)
    return _err(500, "Something went wrong on the server. Your saved steps are safe.", "INTERNAL")


# ------------------------------------------------------------------------------------------- owner isolation
def owner(x_svara_owner: Optional[str] = Header(default=None)) -> Optional[str]:
    """Hash of the random token a browser profile created. The token itself is never stored."""
    if x_svara_owner is None:
        return None
    if not re.fullmatch(r"[A-Za-z0-9_-]{22,128}", x_svara_owner):
        raise HTTPException(400, "The profile token is not valid.")
    return hashlib.sha256(x_svara_owner.encode()).hexdigest()


def _load(session_id: str, own: Optional[str]) -> DerivationSession:
    rec = store().load_session_record(session_id)
    if not rec or (rec["owner_hash"] and rec["owner_hash"] != own):
        raise HTTPException(404, "Session not found")  # same answer either way, so ids cannot be probed
    s = DerivationSession(rec["pack"], rec["mode"], rec["audio_mode"], rec["scaffold_stage"], rec["steps"], session_id, rec["status"])
    s.owner_hash = rec["owner_hash"]  # type: ignore[attr-defined]
    return s


def _save(s: DerivationSession, own: Optional[str], note: Optional[str] = None) -> None:
    store().save_session(s.session_id, s.pack, s.mode, s.audio_mode, s.scaffold_stage, s.steps, note, own, s.status)


def _no_open_assessment(own: Optional[str]) -> None:
    if own and store().has_open_assessment(own):
        raise ExamModeLockError("An assessment is open for this profile. Finish it before using help, import or AI.")


SessionId = Field(pattern=r"^[A-Za-z0-9_.:-]{1,80}$")


class VerifySceneRequest(BaseModel):
    prose: ProseGivens
    pixel_summary: PixelTopologySummary
    vlm_scene: MSEGScene


class CreateSessionRequest(BaseModel):
    session_id: str = SessionId
    pack_id: str = Field(min_length=1, max_length=120)
    title: Optional[str] = Field(default=None, max_length=300)
    locale: Optional[LocaleCode] = None
    allowed_symbols: Optional[List[str]] = Field(default=None, max_length=40)
    prose_givens: Dict[str, float] = Field(default_factory=dict)
    initial_expression: Optional[str] = Field(default=None, max_length=256)
    problem_statement: str = Field(default="", max_length=8000)
    relations: List[str] = Field(default_factory=list, max_length=20)
    forbidden_answer_tokens: List[str] = Field(default_factory=list, max_length=40)
    mode: WorkspaceMode = WorkspaceMode.GUIDED_PRACTICE
    audio_mode: AudioOutputMode = AudioOutputMode.SCREEN_READER_NATIVE
    scaffold_stage: ScaffoldStage = ScaffoldStage.GUIDED_COMPLETION
    item: Literal["main", "transfer"] = "main"
    scene: Optional[MSEGScene] = None
    data_table: Optional[DataTableSpec] = None
    parallel_resistors: Optional[tuple[float, float]] = None


class StepInputRequest(BaseModel):
    utterance_or_expression: str = Field(default="", max_length=400)
    is_spoken_utterance: bool = False
    structural_action: Optional[IntentAction] = None
    operand_expr: Optional[str] = Field(default=None, max_length=256)
    target_symbol: Optional[str] = Field(default=None, max_length=32)
    parallel_resistors: Optional[tuple[float, float]] = None
    assumed_branch_tag: Optional[str] = Field(default=None, max_length=80)


class CompileProblemRequest(BaseModel):
    pack_id: str = Field(min_length=1, max_length=120)
    title: str = Field(max_length=300)
    problem_text: str = Field(max_length=8000)
    domain: DomainKind = "algebra"
    locale: LocaleCode = LocaleCode.HI
    allowed_symbols: List[str] = Field(max_length=40)
    initial_expression: str = Field(max_length=256)
    raw_table_text: Optional[str] = Field(default=None, max_length=60_000)
    raster_grid: Optional[List[List[float]]] = Field(default=None, max_length=1200)
    forbidden_answer_tokens: List[str] = Field(default_factory=list, max_length=40)


class TeacherConfirmRequest(BaseModel):
    teacher_note: str = Field(default="Checked against the printed figure.", min_length=3, max_length=500)


class HintRequest(BaseModel):
    level: int = Field(default=1, ge=1, le=2)


class StageRequest(BaseModel):
    scaffold_stage: ScaffoldStage


class TableOpRequest(BaseModel):
    table: DataTableSpec
    op: str
    cells: List[tuple[int, int]] = Field(max_length=60)
    result_symbol: str = Field(default="P", pattern=r"^[A-Za-z](_[A-Za-z0-9]{1,8})?$")


class SyncEntry(BaseModel):
    kind: Literal["step", "withdraw"] = "step"
    raw_expression: str = Field(max_length=256)
    assumed_branch_tag: Optional[str] = Field(default=None, max_length=80)
    committed_at: str = Field(pattern=r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z$")
    sha256_chain_hash: str = Field(pattern=r"^[0-9a-f]{64}$")


class SyncRequest(BaseModel):
    pack: SvaraPack
    mode: WorkspaceMode
    status: Literal["open", "finished"] = "open"
    scaffold_stage: ScaffoldStage = ScaffoldStage.GUIDED_COMPLETION
    audio_mode: AudioOutputMode = AudioOutputMode.SCREEN_READER_NATIVE
    steps: List[SyncEntry] = Field(min_length=1, max_length=200)


class SvaraFile(BaseModel):
    content_base64: str = Field(max_length=1_000_000)


# ------------------------------------------------------------------------------------------- shell
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def serve_pwa_root() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html", media_type="text/html; charset=utf-8")


@app.get("/manifest.json", include_in_schema=False)
def serve_manifest() -> FileResponse:
    return FileResponse(STATIC_DIR / "manifest.json", media_type="application/manifest+json")


@app.get("/sw.js", include_in_schema=False)
def serve_service_worker() -> Response:
    """Fill the precache list and version from the files being served, so the two can never drift apart."""
    names = sorted(p for p in STATIC_DIR.rglob("*") if p.is_file() and p.name != "sw.js")
    digest = hashlib.sha256()
    for p in names:
        digest.update(p.relative_to(STATIC_DIR).as_posix().encode() + b"\0" + p.read_bytes())
    template = (STATIC_DIR / "sw.js").read_text(encoding="utf-8")
    digest.update(template.encode())
    skip = ("index.html", "manifest.json")
    files = ["/", "/manifest.json"] + ["/static/" + r for p in names if (r := p.relative_to(STATIC_DIR).as_posix()) not in skip]
    return Response(template.replace("__VERSION__", digest.hexdigest()[:16]).replace("__FILES__", json.dumps(files)), media_type="text/javascript")


@app.get("/healthz")
@app.get("/api/v5/health")
def health() -> dict:
    return {"status": "ok", "version": __version__, "schema_version": store().schema_version, "genai": "configured" if _GENAI.live_api_available else "not_configured"}


# ------------------------------------------------------------------------------------------- compile
@app.post("/api/v4/concordance/verify", response_model=MSEGScene)
def api_verify_scene(req: VerifySceneRequest) -> MSEGScene:
    return verify_scene_3way_concordance(req.prose, req.pixel_summary, req.vlm_scene)


@app.post("/api/v5/concordance/verify", response_model=MSEGScene)
def api_verify_scene_v5(req: VerifySceneRequest) -> MSEGScene:
    return verify_scene_v5(req.prose, req.pixel_summary, req.vlm_scene)


@app.get("/api/v5/packs")
def api_list_bundled_packs() -> List[dict]:
    return [public_pack(p) for p in (build_bundled_curriculum_packs() if lab_on() else product_problems())]


@app.post("/api/v5/import", response_model=CompileResult)
def api_import(req: ImportRequest, own: Optional[str] = Depends(owner)) -> CompileResult:
    """Compile prose, a table, a diagram or an HTML page into a validated problem."""
    _no_open_assessment(own)
    if not lab_on() and (req.table_text or req.svg_text or req.image_base64 or req.html_text or req.domain not in ("auto", "algebra")):
        raise CompileError("SvaraGanit reads text and photographed questions only.", "NOT_IN_PRODUCT")
    res = compile_import(req if lab_on() else req.model_copy(update={"domain": "algebra"}), _GENAI)
    if res.pack and own:
        store().save_pack(res.pack, own)
    return res


class PhotoRequest(BaseModel):
    image_base64: str = Field(min_length=1, max_length=5_700_000)
    locale: LocaleCode = LocaleCode.EN
    send_to_google: Literal[True]  # the learner agreed to this photo being sent


@app.post("/api/v5/photo", response_model=PhotoResult)
def api_photo(req: PhotoRequest, own: Optional[str] = Depends(owner)) -> PhotoResult:
    """Read the questions on a photographed page twice and report every disagreement. The photo is not stored."""
    _no_open_assessment(own)
    try:
        data = base64.b64decode(re.sub(r"^data:[\w/+.-]+;base64,", "", req.image_base64), validate=True)
    except ValueError as exc:
        raise ImageError("The image data is not valid.", "BAD_IMAGE") from exc
    try:
        return read_photo(data, req.locale.value, _GENAI)
    except GenAIError as exc:
        return _err(503, "The photo could not be read just now.", "NO_AI" if exc.code == "NOT_CONFIGURED" else "PHOTO_FAILED")  # type: ignore[return-value]


@app.post("/api/v5/compile")
def api_compile_problem(req: CompileProblemRequest, own: Optional[str] = Depends(owner)) -> dict:
    """v5.0 shape. The diagram tier now comes from tracing the drawing, not from counting loops."""
    import numpy as np

    _no_open_assessment(own)
    ast = parse_equation_to_ast(req.initial_expression, req.allowed_symbols)
    givens = extract_prose_givens(req.problem_text)
    scene, table = None, None
    if req.domain == "data_table" and req.raw_table_text:
        table = compile_data_table(req.pack_id, req.title, req.raw_table_text)
    elif req.domain in ("dc_circuit", "planar_geometry"):
        if req.raster_grid is not None:
            if len({len(r) for r in req.raster_grid}) != 1 or not 0 < len(req.raster_grid[0]) <= 1200:
                raise ImageError("The image grid must be rectangular.", "BAD_IMAGE")
            scene = compile_diagram(req.pack_id, req.domain, givens, gray=np.asarray(req.raster_grid, dtype=float)).scene
        else:
            scene = MSEGScene(problem_id=req.pack_id, domain=req.domain, discordance_reasons=["NO_IMAGE_SUPPLIED"])
    pack = SvaraPack(pack_id=req.pack_id, title=req.title, problem_statement=req.problem_text, domain=req.domain, locale=req.locale, allowed_symbols=req.allowed_symbols, prose_givens=givens.symbols,
                     initial_expression=req.initial_expression, initial_ast=ast, scene=scene, data_table=table)
    return public_pack(pack)


@app.post("/api/v5/tables/operation")
def api_table_operation(req: TableOpRequest) -> dict:
    try:
        r = table_operation(req.table, req.op, req.cells, req.result_symbol)
    except IndexError as exc:
        raise TableError("That cell does not exist.", "NEEDS_CELLS") from exc
    return {**r, "cells": [c.model_dump() for c in r["cells"]]}


@app.post("/api/v5/packs/read")
def api_read_svara(req: SvaraFile, own: Optional[str] = Depends(owner)) -> dict:
    """Open a .svara file written by v4 or v5."""
    _no_open_assessment(own)
    try:
        return public_pack(deserialize_pack_gzip(base64.b64decode(req.content_base64, validate=True)))
    except (ValueError, TypeError) as exc:  # includes bad base64, JSON, schema and expression errors
        raise CompileError("This is not a readable .svara file.", "BAD_PACK") from exc


@app.post("/api/v5/packs/write")
def api_write_svara(pack: SvaraPack) -> Response:
    return Response(serialize_pack_gzip(pack), media_type="application/octet-stream", headers={"Content-Disposition": 'attachment; filename="problem.svara"'})


# ------------------------------------------------------------------------------------------- sessions
def _dom(s: DerivationSession, i: int) -> dict:
    return render_accessible_disclosure_html(s.steps[i].ast, s.steps[i].concise_diff_speech, locale=s.pack.locale, audio_mode=s.audio_mode)


@app.post("/api/v4/sessions")
@app.post("/api/v5/sessions")
def api_create_session(req: CreateSessionRequest, own: Optional[str] = Depends(owner)) -> dict:
    bundled = get_bundled_pack_map()
    if req.pack_id in bundled and req.initial_expression is None:
        pack = bundled[req.pack_id]
        if req.item == "transfer":
            pack = item_as_pack(pack, "transfer")
        if req.locale is not None:
            pack.locale = req.locale
    elif own and req.initial_expression is None and (saved := store().load_pack(req.pack_id, own)):
        pack = saved
    else:
        if not req.initial_expression or not req.allowed_symbols or not req.title or not req.locale:
            raise HTTPException(400, "Custom session creation requires title, locale, allowed_symbols, and initial_expression.")
        for r in req.relations:
            parse_equation_to_ast(r, req.allowed_symbols)
        pack = SvaraPack(pack_id=req.pack_id, title=req.title, problem_statement=req.problem_statement, locale=req.locale, allowed_symbols=req.allowed_symbols, prose_givens=req.prose_givens,
                         initial_expression=req.initial_expression, initial_ast=parse_equation_to_ast(req.initial_expression, req.allowed_symbols), scene=req.scene, data_table=req.data_table,
                         parallel_resistors=req.parallel_resistors, forbidden_answer_tokens=req.forbidden_answer_tokens, relations=req.relations)
    with _WRITE_LOCK:
        old = store().load_session_record(req.session_id)
        if old:
            if old["owner_hash"] and old["owner_hash"] != own:
                raise HTTPException(409, "This session id is already in use.")
            if old["mode"] in LOCKED_MODES or old["owner_hash"]:  # an assessment record cannot be reset by reusing its id
                raise SessionStateError("This session id is already in use.")
            store().delete_session(req.session_id)
        s = DerivationSession(pack, req.mode, req.audio_mode, req.scaffold_stage, session_id=req.session_id)
        _save(s, own)
        store().audit(req.session_id, "CREATED", req.mode.value)
    return {"session_id": req.session_id, "mode": req.mode.value, "pack": public_pack(pack), "initial_speech": s.steps[0].concise_diff_speech, "steps": [x.model_dump() for x in s.steps], "accessible_dom": _dom(s, 0)}


@app.get("/api/v5/sessions")
def api_list_sessions(own: Optional[str] = Depends(owner)) -> List[dict]:
    if not own:
        raise HTTPException(400, "A profile token is required to list sessions.")
    return store().list_sessions(own)


@app.get("/api/v5/sessions/{session_id}")
def api_get_session(session_id: str, own: Optional[str] = Depends(owner)) -> dict:
    s = _load(session_id, own)
    return {"session_id": session_id, "mode": s.mode.value, "status": s.status, "scaffold_stage": int(s.scaffold_stage), "pack": public_pack(s.pack), "steps": [x.model_dump() for x in s.steps],
            "chain_valid": s.verify_exam_audit_chain(), "solved": s.solved()}


def _intent(s: DerivationSession, req: StepInputRequest) -> ASTIntent:
    if req.structural_action is not None:
        return ASTIntent(action=req.structural_action, operand_expr=req.operand_expr, target_symbol=req.target_symbol,
                         readback_text=readback(req.structural_action, req.operand_expr or req.target_symbol, s.pack.locale.value))
    if req.is_spoken_utterance:
        if s.mode in LOCKED_MODES:
            if s.mode == WorkspaceMode.EXAM_SLATE:
                raise ExamModeLockError("Speech recognition is off in the assessment slate, because the browser may send audio to an online service. Use the keyboard or the action tiles.")
            return normalize_vernacular_math_utterance(req.utterance_or_expression, s.pack.allowed_symbols, s.pack.locale.value)
        _no_open_assessment(getattr(s, "owner_hash", None))
        return _GENAI.resolve_spoken_intent(req.utterance_or_expression, s.pack.locale, s.current.raw_expression, s.pack.allowed_symbols, s.pack.prose_givens)
    return ASTIntent(action="COMMIT_EXPRESSION", operand_expr=req.utterance_or_expression, readback_text=req.utterance_or_expression)


class IntentRequest(BaseModel):
    utterance: str = Field(min_length=1, max_length=400)
    locale: LocaleCode
    current_expression: str = Field(max_length=256)
    allowed_symbols: List[str] = Field(max_length=40)
    known_symbols: List[str] = Field(default_factory=list, max_length=40)


@app.post("/api/v5/intent")
def api_intent(req: IntentRequest, own: Optional[str] = Depends(owner)) -> dict:
    """Interpret one utterance the on-device grammar could not read. Nothing is stored or committed."""
    _no_open_assessment(own)
    i = _GENAI.resolve_spoken_intent(req.utterance, req.locale, req.current_expression, req.allowed_symbols, dict.fromkeys(req.known_symbols, 0.0))
    return {**i.model_dump(), "label": LIVE if i.provenance == "live_genai" else OFFLINE}


def _legacy_value_error(exc: ValueError) -> HTTPException:
    return HTTPException(400, str(exc))


@app.post("/api/v5/sessions/{session_id}/preview-intent")
def api_preview_step_intent(session_id: str, req: StepInputRequest, own: Optional[str] = Depends(owner)) -> dict:
    s = _load(session_id, own)
    return s.preview_intent(_intent(s, req))


@app.post("/api/v4/sessions/{session_id}/steps")
@app.post("/api/v5/sessions/{session_id}/steps")
def api_commit_step(session_id: str, req: StepInputRequest, own: Optional[str] = Depends(owner)) -> dict:
    with _WRITE_LOCK:
        s = _load(session_id, own)
        intent = _intent(s, req)
        try:
            rec = s.commit_intent(intent, req.parallel_resistors, req.assumed_branch_tag)
        except (UnsafeExpressionError, SessionStateError):
            raise
        except ValueError as exc:
            raise _legacy_value_error(exc) from exc
        _save(s, own)
    return {"readback": intent.readback_text if (req.is_spoken_utterance or req.structural_action) else None, "step": rec.model_dump(), "accessible_dom": _dom(s, -1), "solved": s.solved(),
            "suggested_stage": int(advance_guidance_fading_stage(s.scaffold_stage, s.consecutive_unassisted_passes)) if s.mode not in LOCKED_MODES else None}


@app.post("/api/v5/sessions/{session_id}/undo")
def api_undo(session_id: str, own: Optional[str] = Depends(owner)) -> dict:
    with _WRITE_LOCK:
        s = _load(session_id, own)
        rec = s.withdraw_last()
        _save(s, own)
    return {"step": rec.model_dump(), "current_expression": s.current.raw_expression}


@app.post("/api/v5/sessions/{session_id}/stage")
def api_stage(session_id: str, req: StageRequest, own: Optional[str] = Depends(owner)) -> dict:
    with _WRITE_LOCK:
        s = _load(session_id, own)
        if s.mode in LOCKED_MODES:
            raise ExamModeLockError("Support level cannot change in this mode.")
        s.scaffold_stage = req.scaffold_stage
        _save(s, own)
    return {"scaffold_stage": int(s.scaffold_stage)}


@app.post("/api/v4/sessions/{session_id}/hint")
@app.post("/api/v5/sessions/{session_id}/hint")
def api_request_hint(session_id: str, req: Optional[HintRequest] = None, own: Optional[str] = Depends(owner)) -> dict:
    s = _load(session_id, own)
    level = req.level if req else 1
    s.request_ai_hint(level=level)  # raises in locked modes before anything else happens
    _no_open_assessment(getattr(s, "owner_hash", None))
    code = s.hint_code()
    hint, prov = _GENAI.generate_validated_hint(code, s.pack.locale, s.forbidden(), level)
    store().audit(session_id, "HINT", f"{code} level={level} {prov}")
    return {"hint": hint, "scaffold_stage": s.scaffold_stage.name, "code": code, "level": level, "provenance": prov}


@app.post("/api/v5/sessions/{session_id}/finish")
def api_finish(session_id: str, own: Optional[str] = Depends(owner)) -> dict:
    with _WRITE_LOCK:
        s = _load(session_id, own)
        s.finish()
        _save(s, own)
        store().audit(session_id, "FINISHED", s.steps[-1].sha256_chain_hash or "")
    return {"status": s.status, "final_sha256_hash": s.steps[-1].sha256_chain_hash, "chain_valid": s.verify_exam_audit_chain()}


@app.get("/api/v5/sessions/{session_id}/review")
def api_review(session_id: str, own: Optional[str] = Depends(owner)) -> dict:
    return {"steps": _load(session_id, own).review()}


@app.post("/api/v5/sessions/{session_id}/teacher-confirm")
def api_teacher_confirm_tier2(session_id: str, req: TeacherConfirmRequest, own: Optional[str] = Depends(owner)) -> dict:
    with _WRITE_LOCK:
        s = _load(session_id, own)
        if s.mode in LOCKED_MODES or s.status != "open":
            raise ExamModeLockError("A figure cannot be confirmed inside a locked or finished session.")
        part = s.pack.scene or s.pack.data_table
        if part is None:
            raise HTTPException(400, "This problem has no diagram or table to confirm.")
        store().confirm_tier2_scene(session_id, req.teacher_note)
    return {"session_id": session_id, "verification_tier": part.verification_tier.value, "human_confirmed": True, "teacher_note": req.teacher_note}


@app.put("/api/v5/sessions/{session_id}/sync")
def api_sync(session_id: str, req: SyncRequest, own: Optional[str] = Depends(owner)) -> dict:
    """Accept a ledger written offline. The server recomputes every hash and verdict and only ever appends."""
    if not own:
        raise HTTPException(400, "A profile token is required to sync.")
    if not re.fullmatch(r"[A-Za-z0-9_.:-]{1,80}", session_id):
        raise HTTPException(400, "The session id is not valid.")
    pack = req.pack
    pack.initial_ast = parse_equation_to_ast(pack.initial_expression, pack.allowed_symbols)
    bundled = get_bundled_pack_map()
    base = pack.pack_id.split(":")[0]
    if base in bundled:  # never trust a client copy of our own item
        real = item_as_pack(bundled[base], "transfer") if pack.pack_id.endswith(":transfer") else bundled[base]
        if pack_digest(real) != pack_digest(pack) and pack.pack_id in (real.pack_id, base):
            raise HTTPException(409, "This copy of the problem differs from the server's copy.")
        if pack.pack_id == real.pack_id:
            real.locale = pack.locale
            if real.scene and pack.scene:
                real.scene.human_confirmed = pack.scene.human_confirmed
            pack = real
    with _WRITE_LOCK:
        rec = store().load_session_record(session_id)
        if rec and rec["owner_hash"] != own:
            raise HTTPException(409, "This session id is already in use.")
        if rec:
            s = _load(session_id, own)
            if s.mode != req.mode or pack_digest(s.pack) != pack_digest(pack):
                raise SessionStateError("The mode or problem of a saved session cannot change.")
            have = [x.sha256_chain_hash for x in s.steps]
            if have != [x.sha256_chain_hash for x in req.steps[: len(have)]]:
                if [x.sha256_chain_hash for x in req.steps] == have[: len(req.steps)]:
                    return _sync_reply(s)  # the device is behind; it can catch up from this reply
                raise SessionStateError("The offline copy and the saved copy have different histories. Both were kept.")
            if s.status == "finished" and len(req.steps) > len(have):
                raise SessionStateError("This session is finished and can no longer be changed.")
        else:
            first = req.steps[0]
            if first.kind != "step" or first.raw_expression != pack.initial_expression:
                raise SessionStateError("The offline record does not start from this problem.")
            s = DerivationSession(pack, req.mode, req.audio_mode, req.scaffold_stage, session_id=session_id, started_at=first.committed_at)
            if s.steps[0].sha256_chain_hash != first.sha256_chain_hash:
                raise SessionStateError("The offline record failed its integrity check at line 0.")
        s.scaffold_stage = req.scaffold_stage
        for e in req.steps[len(s.steps):]:
            try:
                r = s.withdraw_last(e.committed_at) if e.kind == "withdraw" else s.commit_step(e.raw_expression, None, e.assumed_branch_tag, "offline_sync", e.committed_at)
            except (UnsafeExpressionError, SessionStateError):
                raise
            except ValueError as exc:
                raise _legacy_value_error(exc) from exc
            if r.sha256_chain_hash != e.sha256_chain_hash:
                raise SessionStateError(f"The offline record failed its integrity check at line {r.step_index}.")
        if req.status == "finished" and s.status == "open":
            s.finish()
        _save(s, own)
        store().audit(session_id, "SYNCED", str(len(s.steps)))
    return _sync_reply(s)


def _sync_reply(s: DerivationSession) -> dict:
    return {"session_id": s.session_id, "status": s.status, "count": len(s.steps), "final_sha256_hash": s.steps[-1].sha256_chain_hash,
            "verdicts": [{"step_index": x.step_index, "valid": x.is_mathematically_valid, "code": x.misconception_code} for x in s.steps]}


@app.get("/api/v4/sessions/{session_id}/export")
@app.get("/api/v5/sessions/{session_id}/export")
def api_export_session(session_id: str, own: Optional[str] = Depends(owner)) -> dict:
    return _load(session_id, own).export_dual_submission()


@app.get("/api/v5/sessions/{session_id}/export/{kind}")
def api_export_file(session_id: str, kind: Literal["teacher.html", "math.brf", "text.brf", "record.json"], own: Optional[str] = Depends(owner)) -> Response:
    data, media, name = export_file(_load(session_id, own), kind)
    return Response(data, media_type=media, headers={"Content-Disposition": f'attachment; filename="{name}"'})


# ------------------------------------------------------------------------------------------- teacher and student
def _person(own: Optional[str] = Depends(owner)) -> str:
    if not own:
        raise HTTPException(400, "A profile token is required.")
    return own


def _task(code: str, teacher: Optional[str] = None) -> dict:
    t = store().task(re.sub(r"[\s-]", "", code).upper()[:20])
    if not t or (teacher and t["teacher"] != teacher):  # same answer either way, so codes cannot be probed
        raise HTTPException(404, "No question has this code.")
    return t


@app.post("/api/v5/class/tasks")
def api_new_task(req: TaskRequest, me: str = Depends(_person)) -> dict:
    """A teacher's question. It is checked now, so a student is never sent something that cannot be finished."""
    if len(store().tasks_of(me)) >= MAX_TASKS:
        return _err(409, "Delete an old question first.", "TOO_MANY")  # type: ignore[return-value]
    question, code = req.question.strip(), new_code()
    if req.kind == "reaction":
        question = Reaction(question).text()  # without its numbers: those are the answer
        body = json.dumps({"reaction": question, "problem_statement": question, "locale": req.locale.value})
    else:
        res = compile_import(ImportRequest(problem_text=question, locale=req.locale, domain="algebra"), _GENAI)
        if not res.pack:
            raise CompileError("No equation was found in the question.", "NO_EQUATION")
        body = res.pack.model_copy(update={"pack_id": f"task_{code}"}).model_dump_json()
    title = " ".join(question.split())[:80]
    store().save_task(code, me, req.kind, title, body)
    return {"code": code, "kind": req.kind, "title": title}


@app.get("/api/v5/class/tasks")
def api_my_tasks(me: str = Depends(_person)) -> List[dict]:
    return store().tasks_of(me)


@app.get("/api/v5/class/tasks/{code}")
def api_open_task(code: str) -> dict:
    """What a student sees after entering the code. Nothing here says who the teacher is."""
    t = _task(code)
    body = json.loads(t["body"])
    return {"code": t["code"], "kind": t["kind"], "title": t["title"], "task": body if t["kind"] == "reaction" else public_pack(SvaraPack.model_validate(body))}


@app.delete("/api/v5/class/tasks/{code}")
def api_delete_task(code: str, me: str = Depends(_person)) -> dict:
    store().delete_task(_task(code, me)["code"])
    return {"deleted": True}


@app.put("/api/v5/class/tasks/{code}/work")
def api_hand_in(code: str, req: HandInRequest, me: str = Depends(_person)) -> dict:
    t = _task(code)
    body = json.loads(t["body"])
    work = check_reaction(body["reaction"], req) if t["kind"] == "reaction" else check_equation(SvaraPack.model_validate(body), req)
    with _WRITE_LOCK:
        old = store().handin_of(t["code"], me, req.session_id)
        if old:
            before = json.loads(old)["lines"]
            if [(x["kind"], x["expression"]) for x in before] != [(x["kind"], x["expression"]) for x in work["lines"][: len(before)]]:
                raise SessionStateError("Lines already sent to the teacher cannot change.")
        elif len(store().handins_for(t["code"])) >= MAX_HANDINS:
            return _err(409, "This question has too many answers.", "TOO_MANY")  # type: ignore[return-value]
        at = store().save_handin(new_code() + new_code(), t["code"], me, req.session_id, " ".join(req.name.split()) or "?", json.dumps(work, ensure_ascii=False))
    return {"sent_at": at, "solved": work["solved"], "lines": len(work["lines"])}


@app.get("/api/v5/class/tasks/{code}/work")
def api_class_work(code: str, me: str = Depends(_person)) -> dict:
    t = _task(code, me)
    body = json.loads(t["body"])
    return {"code": t["code"], "kind": t["kind"], "title": t["title"], "question": body["problem_statement"], "symbols": body.get("allowed_symbols"),
            "work": [{**{k: h[k] for k in ("id", "name", "sent_at", "comments")}, **json.loads(h["work"])} for h in store().handins_for(t["code"])]}


@app.put("/api/v5/class/work/{handin_id}/comment")
def api_comment(handin_id: str, req: CommentRequest, me: str = Depends(_person)) -> dict:
    h = store().handin_teacher(handin_id)
    if not h or h["teacher"] != me:
        raise HTTPException(404, "This work was not found.")
    if req.line >= len(json.loads(h["work"])["lines"]):
        raise HTTPException(422, "There is no such line.")
    text = " ".join(req.text.split())
    store().set_comment(handin_id, req.line, text)
    return {"line": req.line, "text": text}


@app.get("/api/v5/class/comments")
def api_my_comments(me: str = Depends(_person)) -> List[dict]:
    """Every comment on work this student sent."""
    return store().comments_for(me)


@app.delete("/api/v5/owner-data")
def api_wipe(own: Optional[str] = Depends(owner)) -> dict:
    if not own:
        raise HTTPException(400, "A profile token is required.")
    return {"deleted_sessions": store().wipe_owner(own)}


@app.get("/api/v5/acr", response_model=IS17802ConformanceReport)
def api_get_is17802_acr() -> IS17802ConformanceReport:
    return generate_is17802_acr_report()


__all__ = ["app", "store", "LIVE", "OFFLINE"]
