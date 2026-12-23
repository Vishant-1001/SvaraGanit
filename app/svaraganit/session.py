"""Derivation session: append-only ledger, hash chain, mode locks and step verification."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from fractions import Fraction
from typing import Dict, List, Optional

from .ast_engine import UnsafeExpressionError, apply_intent_node, compute_concise_step_diff, finish, parse_equation_to_ast, unparse, verbalize_ast
from .lexicon import VOCAB, estimate_syllables, format_number
from .models import ASTIntent, AudioOutputMode, ScaffoldStage, StepRecord, SvaraASTNode, SvaraPack, VerificationTier, WorkspaceMode
from .pedagogy import generate_answer_blind_hint, scrub_answer_leakage, template_hint
from .verification import as_values, next_step_code, solve_targets, solved_value, verify_step

HASH_VERSION = 2
LOCKED_MODES = (WorkspaceMode.EXAM_SLATE, WorkspaceMode.TRANSFER_CHECK)


class ExamModeLockError(PermissionError):
    """An action that the current mode forbids (hints, checks, AI, voice or edits)."""


class SessionStateError(ValueError):
    """An illegal state transition, such as writing to a finished session."""


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"


def canonical_json(obj: object) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def pack_digest(pack: SvaraPack) -> str:
    """Digest of the content that decides what the learner was asked."""
    return hashlib.sha256(canonical_json({
        "allowed_symbols": pack.allowed_symbols, "givens": {k: format_number(Fraction(str(v)), True) for k, v in pack.prose_givens.items()},
        "initial_expression": pack.initial_expression, "pack_id": pack.pack_id, "problem_statement": pack.problem_statement})).hexdigest()


def chain_hash(session_id: str, pack_sha: str, mode: str, seq: int, kind: str, expr: str, branch: Optional[str], committed_at: str, prev: str) -> str:
    return hashlib.sha256(canonical_json({"branch": branch or "", "committed_at": committed_at, "expr": expr, "kind": kind, "mode": mode, "pack": pack_sha, "prev": prev,
                                          "seq": seq, "session": session_id, "v": HASH_VERSION})).hexdigest()


class DerivationSession:
    def __init__(self, pack: SvaraPack, mode: WorkspaceMode = WorkspaceMode.GUIDED_PRACTICE, audio_mode: AudioOutputMode = AudioOutputMode.SCREEN_READER_NATIVE,
                 scaffold_stage: ScaffoldStage = ScaffoldStage.GUIDED_COMPLETION, existing_steps: Optional[List[StepRecord]] = None, session_id: str = "local",
                 status: str = "open", started_at: Optional[str] = None) -> None:
        self.pack, self.mode, self.audio_mode, self.scaffold_stage = pack, mode, audio_mode, scaffold_stage
        self.session_id, self.status = session_id, status
        self.consecutive_unassisted_passes = 0
        self._pack_sha = pack_digest(pack)
        self.steps: List[StepRecord] = list(existing_steps or [])
        if not self.steps:
            at = started_at or now_utc()
            self.steps.append(StepRecord(
                step_index=0, raw_expression=pack.initial_expression, ast=pack.initial_ast, concise_diff_speech=verbalize_ast(pack.initial_ast, pack.locale, fold_chunks=True),
                syllable_estimate=0, is_mathematically_valid=None if mode in LOCKED_MODES else True, committed_at=at, hash_version=HASH_VERSION,
                sha256_chain_hash=self._hash(0, "step", pack.initial_expression, None, at, "GENESIS")))

    # ------------------------------------------------------------------ ledger
    def _hash(self, seq: int, kind: str, expr: str, branch: Optional[str], at: str, prev: str) -> str:
        return chain_hash(self.session_id, self._pack_sha, self.mode.value, seq, kind, expr, branch, at, prev)

    def _legacy_hash(self, prev: str, idx: int, expr: str) -> str:
        return hashlib.sha256(f"{self.pack.pack_id}|{self.mode.value}|{prev}|{idx}|{expr}".encode()).hexdigest()

    def active_steps(self) -> List[StepRecord]:
        """Lines still standing after withdrawals. The ledger itself is never shortened."""
        out: List[StepRecord] = []
        for s in self.steps:
            if s.kind == "withdraw":
                if len(out) > 1:
                    out.pop()
            else:
                out.append(s)
        return out

    @property
    def current(self) -> StepRecord:
        return self.active_steps()[-1]

    def reference(self) -> StepRecord:
        """The last correct line: a step is never judged against an earlier mistake."""
        return next(s for s in reversed(self.active_steps()) if s.is_mathematically_valid is not False)

    def _writable(self) -> None:
        if self.status != "open":
            raise SessionStateError("This session is finished and can no longer be changed.")

    def _branch_rule(self, tag: Optional[str]) -> None:
        sc = self.pack.scene
        if sc and sc.verification_tier == VerificationTier.TIER_2_DISCLOSED_AMBIGUITY and not sc.human_confirmed and not tag:
            raise ValueError("Diagram has TIER_2_DISCLOSED_AMBIGUITY: learner or teacher must specify explicit assumed_branch_tag.")
        if tag and len(tag) > 80:
            raise ValueError("The reading name is too long.")

    # ------------------------------------------------------------------ actions
    def _apply(self, intent: ASTIntent) -> SvaraASTNode:
        node = apply_intent_node(self.current.ast, intent, self.pack.allowed_symbols, self.pack.prose_givens,
                                 simplify=self.mode not in LOCKED_MODES and self.scaffold_stage != ScaffoldStage.INDEPENDENT)
        return parse_equation_to_ast(unparse(finish(node)), self.pack.allowed_symbols)

    def preview_intent(self, intent: ASTIntent) -> Dict[str, str]:
        self._writable()
        ast = self._apply(intent)
        return {"action": intent.action, "candidate_expression": unparse(ast), "spoken_preview": verbalize_ast(ast, self.pack.locale), "readback_prompt": intent.readback_text, "provenance": intent.provenance}

    def commit_intent(self, intent: ASTIntent, parallel_resistors: Optional[tuple[float, float]] = None, assumed_branch_tag: Optional[str] = None) -> StepRecord:
        return self.commit_step(unparse(self._apply(intent)), parallel_resistors, assumed_branch_tag, intent.provenance)

    def commit_step(self, raw_expression: str, parallel_resistors: Optional[tuple[float, float]] = None, assumed_branch_tag: Optional[str] = None,
                    provenance: str = "deterministic", committed_at: Optional[str] = None) -> StepRecord:
        self._writable()
        self._branch_rule(assumed_branch_tag)
        ast = parse_equation_to_ast(raw_expression, self.pack.allowed_symbols)
        expr = unparse(ast)
        if len(self.steps) >= 200:
            raise SessionStateError("This session has reached its limit of 200 entries.")
        prev = self.current
        locked = self.mode in LOCKED_MODES
        speech, syllables = compute_concise_step_diff(prev.ast, ast, locale=self.pack.locale)
        valid, code, hint, basis = None, None, None, None
        if not locked:
            v = verify_step(self.reference().ast, ast, as_values(self.pack.prose_givens), self.relations(), parallel=parallel_resistors or self.pack.parallel_resistors)
            valid, code, basis = v.valid, v.code, v.basis or None
            if valid:
                self.consecutive_unassisted_passes += 1
            else:
                self.consecutive_unassisted_passes = 0
                hint = generate_answer_blind_hint(code or "", self.pack.locale, self.forbidden())
        idx, at = len(self.steps), committed_at or now_utc()
        rec = StepRecord(step_index=idx, raw_expression=expr, ast=ast, concise_diff_speech=speech, syllable_estimate=syllables, is_mathematically_valid=valid, misconception_code=code,
                         answer_blind_hint=hint, assumed_branch_tag=assumed_branch_tag, provenance="exam_slate_locked" if locked else provenance, committed_at=at, hash_version=HASH_VERSION, basis=basis,
                         sha256_chain_hash=self._hash(idx, "step", expr, assumed_branch_tag, at, self.steps[-1].sha256_chain_hash or ""))
        self.steps.append(rec)
        return rec

    def withdraw_last(self, committed_at: Optional[str] = None) -> StepRecord:
        """Undo by appending a withdrawal, so the record keeps what was struck out."""
        self._writable()
        act = self.active_steps()
        if len(act) < 2:
            raise SessionStateError("There is no step to undo.")
        idx, at, target = len(self.steps), committed_at or now_utc(), act[-2]
        msg = f"{VOCAB[self.pack.locale.value]['step_recorded']}: {verbalize_ast(target.ast, self.pack.locale, True)}"
        rec = StepRecord(step_index=idx, raw_expression=act[-1].raw_expression, ast=act[-1].ast, concise_diff_speech=msg, syllable_estimate=estimate_syllables(msg, self.pack.locale.value), kind="withdraw",
                         committed_at=at, hash_version=HASH_VERSION, sha256_chain_hash=self._hash(idx, "withdraw", act[-1].raw_expression, None, at, self.steps[-1].sha256_chain_hash or ""))
        self.steps.append(rec)
        return rec

    def finish(self) -> None:
        self._writable()
        self.status = "finished"

    def review(self) -> List[dict]:
        """Verdicts for a finished transfer check. Assessment-slate lines are never judged by the system."""
        if self.mode == WorkspaceMode.EXAM_SLATE:
            raise ExamModeLockError("The assessment slate records work. It does not mark it.")
        if self.mode == WorkspaceMode.TRANSFER_CHECK and self.status != "finished":
            raise ExamModeLockError("Finish the transfer task before checking it.")
        out, ref, vals = [], self.steps[0].ast, as_values(self.pack.prose_givens)
        for s in self.active_steps()[1:]:
            v = verify_step(ref, s.ast, vals, self.relations())
            out.append({"step_index": s.step_index, "valid": v.valid, "code": v.code})
            if v.valid:
                ref = s.ast
        return out

    # ------------------------------------------------------------------ knowledge used for checking and hints
    def relations(self) -> List[SvaraASTNode]:
        texts = [self.pack.initial_expression, *self.pack.relations]
        out = []
        for t in dict.fromkeys(texts):
            try:
                out.append(parse_equation_to_ast(t, self.pack.allowed_symbols))
            except UnsafeExpressionError:
                continue
        return out

    def forbidden(self) -> List[str]:
        """Answers a hint must not reveal, worked out by solving the problem on the server."""
        vals = solve_targets(self.relations(), as_values(self.pack.prose_givens))
        return list(dict.fromkeys([*self.pack.forbidden_answer_tokens, *(format_number(v) for v in vals.values())]))

    def hint_code(self) -> str:
        cur = self.current
        return cur.misconception_code or "GENERAL_NON_EQUIVALENT_STEP" if cur.is_mathematically_valid is False else next_step_code(cur.ast, as_values(self.pack.prose_givens))

    def request_ai_hint(self, candidate_llm_hint: Optional[str] = None, level: int = 1) -> str:
        if self.mode in LOCKED_MODES:
            raise ExamModeLockError("Hints and checks are locked in this mode.")
        code = self.hint_code()
        if candidate_llm_hint:
            return scrub_answer_leakage(candidate_llm_hint, self.forbidden(), self.pack.locale, code, level)
        return template_hint(code, self.pack.locale, level)

    def solved(self) -> bool:
        if self.mode in LOCKED_MODES or self.current.is_mathematically_valid is not True:
            return False
        found = solved_value(self.current.ast)
        return found is not None and self.pack.target_symbol in (None, found[0])

    # ------------------------------------------------------------------ integrity
    def verify_exam_audit_chain(self, expected_mode: Optional[WorkspaceMode] = None) -> bool:
        if expected_mode and expected_mode != self.mode:
            return False
        prev = "GENESIS"
        for i, s in enumerate(self.steps):
            if s.step_index != i:
                return False
            want = self._hash(i, s.kind, s.raw_expression, s.assumed_branch_tag, s.committed_at or "", prev) if s.hash_version >= 2 else self._legacy_hash(prev, i, s.raw_expression)
            try:
                same_ast = unparse(s.ast) == unparse(parse_equation_to_ast(s.raw_expression, self.pack.allowed_symbols))
            except UnsafeExpressionError:
                return False
            if s.sha256_chain_hash != want or not same_ast:
                return False
            prev = want
        return True

    def export_dual_submission(self) -> Dict[str, str]:
        from .exports import export_dual_submission

        return export_dual_submission(self)
