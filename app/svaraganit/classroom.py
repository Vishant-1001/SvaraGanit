"""The bridge between a teacher and a student: a question goes out under a short code, working comes back, comments return to the exact line.

There are no accounts. A teacher and a student are each known only by the hash of their browser's random token."""

from __future__ import annotations

import secrets
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field

from .ast_engine import UnsafeExpressionError
from .chemistry import Reaction
from .models import LocaleCode, ScaffoldStage, SvaraPack, WorkspaceMode
from .session import DerivationSession, SessionStateError

ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"  # no 0/O, 1/I/L: they are easily confused, by eye or by ear
MAX_TASKS, MAX_HANDINS = 200, 300


def new_code() -> str:
    return "".join(secrets.choice(ALPHABET) for _ in range(8))


class TaskRequest(BaseModel):
    kind: Literal["equation", "reaction"]
    question: str = Field(min_length=1, max_length=2000)
    locale: LocaleCode = LocaleCode.EN


class Line(BaseModel):
    kind: Literal["step", "withdraw"] = "step"
    raw_expression: str = Field(default="", max_length=256)
    assumed_branch_tag: Optional[str] = Field(default=None, max_length=80)
    committed_at: str = Field(pattern=r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z$")
    sha256_chain_hash: str = Field(default="", max_length=64)
    numbers: List[int] = Field(default_factory=list, max_length=8)


class HandInRequest(BaseModel):
    session_id: str = Field(pattern=r"^[A-Za-z0-9_.:-]{1,80}$")
    name: str = Field(min_length=1, max_length=40)
    lines: List[Line] = Field(min_length=1, max_length=200)


class CommentRequest(BaseModel):
    line: int = Field(ge=-1, le=199)  # -1 is the work as a whole
    text: str = Field(default="", max_length=500)


def check_equation(pack: SvaraPack, req: HandInRequest) -> Dict[str, Any]:
    """Replay the student's lines against the teacher's own question. Nothing the student's device decided is trusted."""
    first = req.lines[0]
    if first.kind != "step" or first.raw_expression != pack.initial_expression:
        raise SessionStateError("This work does not start from the teacher's question.")
    s = DerivationSession(pack, WorkspaceMode.GUIDED_PRACTICE, scaffold_stage=ScaffoldStage.INDEPENDENT, session_id=req.session_id, started_at=first.committed_at)
    for i, e in enumerate(req.lines):
        if i:
            try:
                s.withdraw_last(e.committed_at) if e.kind == "withdraw" else s.commit_step(e.raw_expression, None, e.assumed_branch_tag, "handed_in", e.committed_at)
            except (UnsafeExpressionError, SessionStateError):
                raise
            except ValueError as exc:
                raise SessionStateError(str(exc)) from exc
        if s.steps[i].sha256_chain_hash != e.sha256_chain_hash:
            raise SessionStateError(f"The work failed its integrity check at line {i}.")
    live = {x.step_index for x in s.active_steps()}
    return {"solved": s.solved(), "lines": [{"line": x.step_index, "kind": x.kind, "expression": x.raw_expression, "valid": x.is_mathematically_valid if x.step_index else None,
                                             "code": x.misconception_code, "removed": x.kind == "step" and x.step_index not in live} for x in s.steps]}


def check_reaction(text: str, req: HandInRequest) -> Dict[str, Any]:
    r = Reaction(text)
    out = []
    for i, e in enumerate(req.lines):
        numbers = e.numbers or [1] * len(r.species)
        out.append({"line": i, "kind": "step", "expression": r.text(numbers), "numbers": numbers, "state": r.state(numbers), "removed": False})
    return {"solved": out[-1]["state"] == "balanced", "lines": out}


__all__ = ["TaskRequest", "HandInRequest", "CommentRequest", "check_equation", "check_reaction", "new_code", "MAX_TASKS", "MAX_HANDINS"]
