"""FastAPI REST contracts for SvaraGanit v4.0 (verifiable via TestClient)."""

from __future__ import annotations

from typing import Dict, Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from .accessibility_and_exam import DerivationSession, ExamModeLockError
from .ast_engine import parse_equation_to_ast
from .concordance import verify_scene_3way_concordance
from .models import (
    LocaleCode,
    MSEGScene,
    PixelTopologySummary,
    ProseGivens,
    SvaraPack,
    WorkspaceMode,
)
from .pedagogy import OutOfSymbolTableError, normalize_vernacular_math_utterance

app = FastAPI(title="SvaraGanit v4.0 Core Engine API", version="4.0.0")

_SESSIONS: Dict[str, DerivationSession] = {}


class VerifySceneRequest(BaseModel):
    prose: ProseGivens
    pixel_summary: PixelTopologySummary
    vlm_scene: MSEGScene


class CreateSessionRequest(BaseModel):
    session_id: str
    pack_id: str
    title: str
    locale: LocaleCode
    allowed_symbols: list[str]
    initial_expression: str
    forbidden_answer_tokens: list[str] = []
    mode: WorkspaceMode = WorkspaceMode.GUIDED_PRACTICE
    scene: Optional[MSEGScene] = None


class StepInputRequest(BaseModel):
    utterance_or_expression: str
    is_spoken_utterance: bool = False
    parallel_resistors: Optional[tuple[float, float]] = None
    assumed_branch_tag: Optional[str] = None


@app.post("/api/v4/concordance/verify", response_model=MSEGScene)
def api_verify_scene(req: VerifySceneRequest) -> MSEGScene:
    return verify_scene_3way_concordance(req.prose, req.pixel_summary, req.vlm_scene)


@app.post("/api/v4/sessions")
def api_create_session(req: CreateSessionRequest) -> dict:
    init_ast = parse_equation_to_ast(req.initial_expression, req.allowed_symbols)
    pack = SvaraPack(
        pack_id=req.pack_id,
        title=req.title,
        locale=req.locale,
        allowed_symbols=req.allowed_symbols,
        initial_expression=req.initial_expression,
        initial_ast=init_ast,
        scene=req.scene,
        forbidden_answer_tokens=req.forbidden_answer_tokens,
    )
    session = DerivationSession(pack=pack, mode=req.mode)
    _SESSIONS[req.session_id] = session
    return {
        "session_id": req.session_id,
        "mode": req.mode.value,
        "initial_speech": session.steps[0].concise_diff_speech,
    }


@app.post("/api/v4/sessions/{session_id}/steps")
def api_commit_step(session_id: str, req: StepInputRequest) -> dict:
    session = _SESSIONS.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    try:
        expr = req.utterance_or_expression
        readback = None
        if req.is_spoken_utterance:
            intent = normalize_vernacular_math_utterance(expr, session.pack.allowed_symbols)
            expr = intent.operand_expr or expr
            readback = intent.readback_text

        rec = session.commit_step(
            raw_expression=expr,
            parallel_resistors=req.parallel_resistors,
            assumed_branch_tag=req.assumed_branch_tag,
        )
        return {
            "readback": readback,
            "step": rec.model_dump(),
        }
    except OutOfSymbolTableError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/v4/sessions/{session_id}/hint")
def api_request_hint(session_id: str) -> dict:
    session = _SESSIONS.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    try:
        return {"hint": session.request_ai_hint()}
    except ExamModeLockError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@app.get("/api/v4/sessions/{session_id}/export")
def api_export_session(session_id: str) -> dict:
    session = _SESSIONS.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session.export_dual_submission()
