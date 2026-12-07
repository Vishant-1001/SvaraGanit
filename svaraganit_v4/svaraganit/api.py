"""FastAPI v5.0 Application (100% Backward-Compatible with /api/v4/* + Full /api/v5/* + Offline-First Screen-Reader PWA)."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .accessibility_and_exam import (
    DerivationSession,
    ExamModeLockError,
    generate_is17802_acr_report,
    render_accessible_disclosure_html,
)
from .ast_engine import apply_ast_intent, parse_equation_to_ast
from .concordance import verify_scene_3way_concordance
from .curriculum_packs import build_bundled_curriculum_packs, get_bundled_pack_map
from .extractors import analyze_raster_topology_numpy, compile_data_table
from .genai_gateway import GenAIGateway
from .models import (
    ASTIntent,
    AudioOutputMode,
    DataTableSpec,
    DomainKind,
    IS17802ConformanceReport,
    IntentAction,
    LocaleCode,
    MSEGScene,
    PixelTopologySummary,
    ProseGivens,
    ScaffoldStage,
    SvaraPack,
    WorkspaceMode,
)
from .pedagogy import OutOfSymbolTableError
from .storage import SQLiteSessionStore

STATIC_DIR = Path(__file__).resolve().parent / "static"
DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / "svaraganit_sessions.sqlite3"

app = FastAPI(
    title="SvaraGanit v5.0 — Accessible Multi-Step STEM & Exam Slate Workspace",
    version="5.0.0",
)

if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

_STORE = SQLiteSessionStore(DEFAULT_DB_PATH)
_SESSIONS: Dict[str, DerivationSession] = {}
_GENAI = GenAIGateway(allow_live_api=False)


def _persist_session(session_id: str, session: DerivationSession, teacher_note: Optional[str] = None) -> None:
    _SESSIONS[session_id] = session
    _STORE.save_session(
        session_id=session_id,
        pack=session.pack,
        mode=session.mode,
        audio_mode=session.audio_mode,
        scaffold_stage=session.scaffold_stage,
        steps=session.steps,
        teacher_confirmed_note=teacher_note,
    )


def _get_or_restore_session(session_id: str) -> DerivationSession:
    if session_id in _SESSIONS:
        return _SESSIONS[session_id]
    loaded = _STORE.load_session_record(session_id)
    if not loaded:
        raise HTTPException(status_code=404, detail="Session not found")
    restored = DerivationSession(
        pack=loaded["pack"],  # type: ignore[arg-type]
        mode=loaded["mode"],  # type: ignore[arg-type]
        audio_mode=loaded["audio_mode"],  # type: ignore[arg-type]
        scaffold_stage=loaded["scaffold_stage"],  # type: ignore[arg-type]
        existing_steps=loaded["steps"],  # type: ignore[arg-type]
    )
    _SESSIONS[session_id] = restored
    return restored


class VerifySceneRequest(BaseModel):
    prose: ProseGivens
    pixel_summary: PixelTopologySummary
    vlm_scene: MSEGScene


class CreateSessionRequest(BaseModel):
    session_id: str
    pack_id: str
    title: Optional[str] = None
    locale: Optional[LocaleCode] = None
    allowed_symbols: Optional[List[str]] = None
    prose_givens: Dict[str, float] = Field(default_factory=dict)
    initial_expression: Optional[str] = None
    forbidden_answer_tokens: List[str] = Field(default_factory=list)
    mode: WorkspaceMode = WorkspaceMode.GUIDED_PRACTICE
    audio_mode: AudioOutputMode = AudioOutputMode.SCREEN_READER_NATIVE
    scene: Optional[MSEGScene] = None
    data_table: Optional[DataTableSpec] = None
    parallel_resistors: Optional[tuple[float, float]] = None


class StepInputRequest(BaseModel):
    utterance_or_expression: str = ""
    is_spoken_utterance: bool = False
    structural_action: Optional[IntentAction] = None
    operand_expr: Optional[str] = None
    target_symbol: Optional[str] = None
    parallel_resistors: Optional[tuple[float, float]] = None
    assumed_branch_tag: Optional[str] = None


class CompileProblemRequest(BaseModel):
    pack_id: str
    title: str
    problem_text: str
    domain: DomainKind = "algebra"
    locale: LocaleCode = LocaleCode.HI
    allowed_symbols: List[str]
    initial_expression: str
    raw_table_text: Optional[str] = None
    raster_grid: Optional[List[List[float]]] = None
    forbidden_answer_tokens: List[str] = Field(default_factory=list)


class TeacherConfirmRequest(BaseModel):
    teacher_note: str = "Verified visual schematic topology against prose givens."


@app.get("/", response_class=HTMLResponse)
def serve_pwa_root() -> HTMLResponse:
    index_file = STATIC_DIR / "index.html"
    if index_file.exists():
        return HTMLResponse(index_file.read_text(encoding="utf-8"))
    return HTMLResponse("<h1>SvaraGanit v5.0 Core API Running</h1>")


@app.get("/manifest.json")
def serve_manifest() -> FileResponse:
    return FileResponse(STATIC_DIR / "manifest.json", media_type="application/manifest+json")


@app.get("/sw.js")
def serve_service_worker() -> FileResponse:
    return FileResponse(STATIC_DIR / "sw.js", media_type="application/javascript")


# ============================================================================
# V4 & V5 SHARED ENDPOINTS (100% BACKWARD COMPATIBILITY PRESERVED)
# ============================================================================
@app.post("/api/v4/concordance/verify", response_model=MSEGScene)
@app.post("/api/v5/concordance/verify", response_model=MSEGScene)
def api_verify_scene(req: VerifySceneRequest) -> MSEGScene:
    return verify_scene_3way_concordance(req.prose, req.pixel_summary, req.vlm_scene)


@app.get("/api/v5/packs", response_model=List[SvaraPack])
def api_list_bundled_packs() -> List[SvaraPack]:
    return build_bundled_curriculum_packs()


@app.post("/api/v5/compile", response_model=SvaraPack)
def api_compile_problem(req: CompileProblemRequest) -> SvaraPack:
    try:
        init_ast = parse_equation_to_ast(req.initial_expression, req.allowed_symbols)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    givens, proposed_scene, _ = _GENAI.propose_scene_from_prose(
        problem_id=req.pack_id,
        problem_text=req.problem_text,
        domain=req.domain,
    )
    scene_out: Optional[MSEGScene] = None
    table_out: Optional[DataTableSpec] = None

    if req.domain == "data_table" and req.raw_table_text:
        table_out = compile_data_table(req.pack_id, req.title, req.raw_table_text)
    elif req.domain in ("dc_circuit", "planar_geometry"):
        if req.raster_grid is not None:
            pix = analyze_raster_topology_numpy(req.raster_grid)
            scene_out = verify_scene_3way_concordance(givens, pix, proposed_scene)
        else:
            scene_out = proposed_scene

    return SvaraPack(
        pack_id=req.pack_id,
        title=req.title,
        problem_statement=req.problem_text,
        domain=req.domain,
        locale=req.locale,
        allowed_symbols=req.allowed_symbols,
        prose_givens=givens.symbols,
        initial_expression=req.initial_expression,
        initial_ast=init_ast,
        scene=scene_out,
        data_table=table_out,
        forbidden_answer_tokens=req.forbidden_answer_tokens,
    )


@app.post("/api/v4/sessions")
@app.post("/api/v5/sessions")
def api_create_session(req: CreateSessionRequest) -> dict:
    bundled = get_bundled_pack_map()
    if req.pack_id in bundled and req.initial_expression is None:
        pack = bundled[req.pack_id].model_copy(deep=True)
        if req.locale is not None:
            pack.locale = req.locale
    else:
        if not req.initial_expression or not req.allowed_symbols or not req.title or not req.locale:
            raise HTTPException(
                status_code=400,
                detail="Custom session creation requires title, locale, allowed_symbols, and initial_expression.",
            )
        try:
            init_ast = parse_equation_to_ast(req.initial_expression, req.allowed_symbols)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        pack = SvaraPack(
            pack_id=req.pack_id,
            title=req.title,
            locale=req.locale,
            allowed_symbols=req.allowed_symbols,
            prose_givens=req.prose_givens,
            initial_expression=req.initial_expression,
            initial_ast=init_ast,
            scene=req.scene,
            data_table=req.data_table,
            parallel_resistors=req.parallel_resistors,
            forbidden_answer_tokens=req.forbidden_answer_tokens,
        )

    session = DerivationSession(pack=pack, mode=req.mode, audio_mode=req.audio_mode)
    _persist_session(req.session_id, session)
    sr_dom = render_accessible_disclosure_html(
        session.steps[0].ast,
        session.steps[0].concise_diff_speech,
        locale=pack.locale,
        audio_mode=req.audio_mode,
    )
    return {
        "session_id": req.session_id,
        "mode": req.mode.value,
        "pack": pack.model_dump(),
        "initial_speech": session.steps[0].concise_diff_speech,
        "steps": [s.model_dump() for s in session.steps],
        "accessible_dom": sr_dom,
    }


def _resolve_request_to_intent(session: DerivationSession, req: StepInputRequest) -> ASTIntent:
    if req.structural_action is not None:
        return ASTIntent(
            action=req.structural_action,
            operand_expr=req.operand_expr,
            target_symbol=req.target_symbol,
            readback_text=f"{req.structural_action} ({req.operand_expr or req.target_symbol or 'all'}) — confirm?",
            provenance="deterministic_grammar",
        )
    if req.is_spoken_utterance:
        if session.mode == WorkspaceMode.EXAM_SLATE:
            # In Exam Slate Mode, use ONLY offline deterministic spoken grammar — zero external GenAI!
            from .pedagogy import normalize_vernacular_math_utterance

            return normalize_vernacular_math_utterance(req.utterance_or_expression, session.pack.allowed_symbols)
        return _GENAI.resolve_spoken_intent(
            utterance=req.utterance_or_expression,
            locale=session.pack.locale,
            current_expression=session.steps[-1].raw_expression,
            allowed_symbols=session.pack.allowed_symbols,
            prose_givens=session.pack.prose_givens,
        )
    return ASTIntent(
        action="COMMIT_EXPRESSION",
        operand_expr=req.utterance_or_expression,
        readback_text=f"{req.utterance_or_expression} — confirm?",
        provenance="deterministic_grammar",
    )


@app.post("/api/v5/sessions/{session_id}/preview-intent")
def api_preview_step_intent(session_id: str, req: StepInputRequest) -> dict:
    session = _get_or_restore_session(session_id)
    try:
        intent = _resolve_request_to_intent(session, req)
        return session.preview_intent(intent)
    except OutOfSymbolTableError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/v4/sessions/{session_id}/steps")
@app.post("/api/v5/sessions/{session_id}/steps")
def api_commit_step(session_id: str, req: StepInputRequest) -> dict:
    session = _get_or_restore_session(session_id)
    try:
        intent = _resolve_request_to_intent(session, req)
        readback = intent.readback_text if (req.is_spoken_utterance or req.structural_action) else None
        next_expr = apply_ast_intent(
            current_expr=session.steps[-1].raw_expression,
            intent=intent,
            allowed_symbols=session.pack.allowed_symbols,
            prose_givens=session.pack.prose_givens,
        )
        rec = session.commit_step(
            raw_expression=next_expr,
            parallel_resistors=req.parallel_resistors,
            assumed_branch_tag=req.assumed_branch_tag,
            provenance=intent.provenance,
        )
        _persist_session(session_id, session)
        sr_dom = render_accessible_disclosure_html(
            rec.ast,
            rec.concise_diff_speech,
            locale=session.pack.locale,
            audio_mode=session.audio_mode,
        )
        return {
            "readback": readback,
            "step": rec.model_dump(),
            "accessible_dom": sr_dom,
        }
    except OutOfSymbolTableError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/v4/sessions/{session_id}/hint")
@app.post("/api/v5/sessions/{session_id}/hint")
def api_request_hint(session_id: str) -> dict:
    session = _get_or_restore_session(session_id)
    try:
        hint = session.request_ai_hint()
        return {"hint": hint, "scaffold_stage": session.scaffold_stage.name}
    except ExamModeLockError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@app.post("/api/v5/sessions/{session_id}/teacher-confirm")
def api_teacher_confirm_tier2(session_id: str, req: TeacherConfirmRequest) -> dict:
    session = _get_or_restore_session(session_id)
    if session.pack.scene:
        session.pack.scene.verification_tier = session.pack.scene.verification_tier.TIER_1_VERIFIED
        session.pack.scene.discordance_reasons = []
    if session.pack.data_table:
        session.pack.data_table.verification_tier = session.pack.data_table.verification_tier.TIER_1_VERIFIED
    _persist_session(session_id, session, teacher_note=req.teacher_note)
    return {
        "session_id": session_id,
        "verification_tier": "TIER_1_VERIFIED",
        "teacher_note": req.teacher_note,
    }


@app.get("/api/v4/sessions/{session_id}/export")
@app.get("/api/v5/sessions/{session_id}/export")
def api_export_session(session_id: str) -> dict:
    session = _get_or_restore_session(session_id)
    return session.export_dual_submission()


@app.get("/api/v5/acr", response_model=IS17802ConformanceReport)
def api_get_is17802_acr() -> IS17802ConformanceReport:
    return generate_is17802_acr_report()
