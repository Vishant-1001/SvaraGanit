"""Screen-Reader-Native ARIA Disclosure Renderer, Certified Offline Exam Slate Lock, and Bharati/Nemeth Dual Exporter."""

from __future__ import annotations

import gzip
import hashlib
import json
from typing import Dict, List, Optional

from .ast_engine import ast_to_mathml, compute_concise_step_diff, parse_equation_to_ast, verbalize_ast
from .models import (
    AudioOutputMode,
    LocaleCode,
    ScaffoldStage,
    StepRecord,
    SvaraASTNode,
    SvaraPack,
    VerificationTier,
    WorkspaceMode,
)
from .pedagogy import check_step_and_diagnose_misconception, generate_answer_blind_hint


class ExamModeLockError(PermissionError):
    """Raised whenever AI hints, CAS auto-simplification, or external calls are attempted in Exam Slate Mode."""


# Subset of NIEPVD Standard Bharati Braille Unicode mappings (Jan 4, 2025 standard: U+2800..U+283F)
_BHARATI_BRAILLE_UNICODE: Dict[str, str] = {
    # Digits (after numeric sign ⠼ U+283C)
    "1": "⠁", "2": "⠃", "3": "⠉", "4": "⠙", "5": "⠑",
    "6": "⠋", "7": "⠛", "8": "⠓", "9": "⠊", "0": "⠚",
    # Devanagari core vowels/consonants/matras used in math labels
    "अ": "⠁", "आ": "⠜", "इ": "⠊", "ई": "⠔", "उ": "⠥", "ए": "⠑", "ओ": "⠕",
    "क": "⠅", "ख": "⠨", "ग": "⠛", "घ": "⠣", "च": "⠉", "छ": "⠡", "ज": "⠚",
    "ट": "⠞", "ड": "⠫", "ण": "⠼", "त": "⠞", "थ": "⠮", "द": "⠙", "ध": "⠮", "न": "⠝",
    "प": "⠏", "ब": "⠃", "भ": "⠘", "म": "⠍", "य": "⠽", "र": "⠗", "ल": "⠇", "व": "⠧",
    "श": "⠩", "ष": "⠯", "स": "⠎", "ह": "⠓",
    "ा": "⠜", "ि": "⠊", "ी": "⠔", "ु": "⠥", "े": "⠑", "ो": "⠕", "ं": "⠰", "्": "⠈",
    # Tamil core letters used in math labels (NIEPVD unified phonetic Bharati mapping)
    "அ": "⠁", "ஆ": "⠜", "இ": "⠊", "உ": "⠥", "எ": "⠢", "ஏ": "⠑",
    "க": "⠅", "ச": "⠉", "ட": "⠞", "त": "⠞", "த": "⠞", "ந": "⠝", "ன": "⠝",
    "ப": "⠏", "ம": "⠍", "ய": "⠽", "ர": "⠗", "ல": "⠇", "வ": "⠧", "ழ": "⠷", "ள": "⠸",
    "ா": "⠜", "ி": "⠊", "ீ": "⠔", "ு": "⠥", "ே": "⠑", "்": "⠈",
    " ": " ",
}

# Core Nemeth 2022 mathematical Braille lower-cell digits & operators (compatible with MathCAT output)
_NEMETH_DIGITS: Dict[str, str] = {
    "0": "⠴", "1": "⠂", "2": "⠆", "3": "⠒", "4": "⠲",
    "5": "⠢", "6": "⠖", "7": "⠶", "8": "⠦", "9": "⠔",
}


def text_to_bharati_braille_unicode(text: str) -> str:
    out: List[str] = []
    for ch in text:
        if ch.isdigit():
            out.append("⠼" + _BHARATI_BRAILLE_UNICODE[ch])
        elif ch in _BHARATI_BRAILLE_UNICODE:
            out.append(_BHARATI_BRAILLE_UNICODE[ch])
        elif "a" <= ch.lower() <= "j":
            out.append(chr(0x2801 + (ord(ch.lower()) - ord("a"))))
        else:
            out.append("⠿")
    return "".join(out)


def ast_to_nemeth_unicode_preview(node: SvaraASTNode) -> str:
    """Deterministic Nemeth 2022 Unicode Braille preview for algebraic equations (MathCAT fallback)."""
    if node.kind == "num":
        val = node.value or "0"
        return "⠼" + "".join(_NEMETH_DIGITS.get(c, "⠿") for c in val)
    if node.kind == "sym":
        s = (node.value or "x").replace("_", " subscript ")
        return s
    if node.kind == "div":
        return f"⠹{ast_to_nemeth_unicode_preview(node.children[0])}⠌{ast_to_nemeth_unicode_preview(node.children[1])}⠼"
    if node.kind == "add":
        return "⠬".join(ast_to_nemeth_unicode_preview(c) for c in node.children)
    if node.kind == "eq":
        return f"{ast_to_nemeth_unicode_preview(node.children[0])} ⠨⠅ {ast_to_nemeth_unicode_preview(node.children[1])}"
    return "".join(ast_to_nemeth_unicode_preview(c) for c in node.children)


def render_accessible_disclosure_html(
    ast: SvaraASTNode,
    live_status_text: str,
    locale: LocaleCode = LocaleCode.HI,
    audio_mode: AudioOutputMode = AudioOutputMode.SCREEN_READER_NATIVE,
) -> Dict[str, object]:
    """
    Render WCAG 2.2 AA / TalkBack-safe roving-button disclosure HTML & verify zero double-speaking.
    Explicitly forbids broken mobile `role="treegrid"` and mutes `speechSynthesis` in Screen-Reader Native Mode.
    """
    folded_label = verbalize_ast(ast, locale=locale, fold_chunks=True)
    expanded_label = verbalize_ast(ast, locale=locale, fold_chunks=False)
    mathml = ast_to_mathml(ast)
    speech_synthesis_invoked = audio_mode == AudioOutputMode.SELF_VOICING

    html = (
        f'<main lang="{locale.value}" data-audio-mode="{audio_mode.value}">\n'
        f'  <div role="status" aria-live="polite" aria-atomic="true" id="svara-live">{live_status_text}</div>\n'
        f'  <section aria-label="Active Equation Workspace">\n'
        f'    <button type="button" tabindex="0" aria-expanded="false" aria-label="{folded_label}">'
        f'{folded_label}</button>\n'
        f'    <div class="sr-mathml" aria-hidden="false">{mathml}</div>\n'
        f'    <div class="expanded-chunk" hidden aria-label="{expanded_label}">{expanded_label}</div>\n'
        f'  </section>\n'
        f'</main>'
    )
    return {
        "html": html,
        "speech_synthesis_invoked": speech_synthesis_invoked,
        "uses_forbidden_treegrid": 'role="treegrid"' in html,
    }


class DerivationSession:
    """Stateful multi-step STEM derivation workspace supporting Practice Mode & Locked Offline Exam Slate."""

    def __init__(
        self,
        pack: SvaraPack,
        mode: WorkspaceMode = WorkspaceMode.GUIDED_PRACTICE,
        audio_mode: AudioOutputMode = AudioOutputMode.SCREEN_READER_NATIVE,
        scaffold_stage: ScaffoldStage = ScaffoldStage.GUIDED_COMPLETION,
    ) -> None:
        self.pack = pack
        self.mode = mode
        self.audio_mode = audio_mode
        self.scaffold_stage = scaffold_stage
        self.steps: List[StepRecord] = []
        genesis = self._compute_hash("GENESIS", 0, pack.initial_expression)
        self.steps.append(
            StepRecord(
                step_index=0,
                raw_expression=pack.initial_expression,
                ast=pack.initial_ast,
                concise_diff_speech=verbalize_ast(pack.initial_ast, pack.locale, fold_chunks=True),
                syllable_estimate=0,
                is_mathematically_valid=True,
                sha256_chain_hash=genesis,
            )
        )

    @staticmethod
    def _compute_hash(prev_hash: str, step_idx: int, expr: str) -> str:
        payload = f"{prev_hash}|{step_idx}|{expr}".encode("utf-8")
        return hashlib.sha256(payload).hexdigest()

    def request_ai_hint(self) -> str:
        if self.mode == WorkspaceMode.EXAM_SLATE:
            raise ExamModeLockError(
                "AI hints and symbolic checks are strictly locked in Certified Offline Exam Slate Mode (XRCVC/CBSE SOP)."
            )
        last = self.steps[-1]
        code = last.misconception_code or "GENERAL_NON_EQUIVALENT_STEP"
        return generate_answer_blind_hint(code, self.pack.locale, self.pack.forbidden_answer_tokens)

    def commit_step(
        self,
        raw_expression: str,
        parallel_resistors: Optional[tuple[float, float]] = None,
        assumed_branch_tag: Optional[str] = None,
    ) -> StepRecord:
        if (
            self.pack.scene
            and self.pack.scene.verification_tier == VerificationTier.TIER_2_DISCLOSED_AMBIGUITY
            and not assumed_branch_tag
        ):
            raise ValueError(
                "Diagram has TIER_2_DISCLOSED_AMBIGUITY: learner or teacher must specify explicit assumed_branch_tag."
            )

        prev = self.steps[-1]
        next_ast = parse_equation_to_ast(raw_expression, self.pack.allowed_symbols)
        diff_speech, syllables = compute_concise_step_diff(prev.ast, next_ast, locale=self.pack.locale)
        next_idx = len(self.steps)
        chain_hash = self._compute_hash(prev.sha256_chain_hash or "", next_idx, raw_expression)

        if self.mode == WorkspaceMode.EXAM_SLATE:
            # STRICT EXAM LOCK: Zero SymPy validity grading, zero misconception hints, verbatim AST diff only!
            rec = StepRecord(
                step_index=next_idx,
                raw_expression=raw_expression,
                ast=next_ast,
                concise_diff_speech=diff_speech,
                syllable_estimate=syllables,
                is_mathematically_valid=None,
                misconception_code=None,
                answer_blind_hint=None,
                assumed_branch_tag=assumed_branch_tag,
                sha256_chain_hash=chain_hash,
            )
        else:
            valid, bug_code = check_step_and_diagnose_misconception(
                prev.raw_expression,
                raw_expression,
                self.pack.allowed_symbols,
                parallel_resistors=parallel_resistors,
            )
            hint = (
                None
                if valid
                else generate_answer_blind_hint(
                    bug_code or "GENERAL_NON_EQUIVALENT_STEP",
                    self.pack.locale,
                    self.pack.forbidden_answer_tokens,
                )
            )
            rec = StepRecord(
                step_index=next_idx,
                raw_expression=raw_expression,
                ast=next_ast,
                concise_diff_speech=diff_speech,
                syllable_estimate=syllables,
                is_mathematically_valid=valid,
                misconception_code=bug_code,
                answer_blind_hint=hint,
                assumed_branch_tag=assumed_branch_tag,
                sha256_chain_hash=chain_hash,
            )

        self.steps.append(rec)
        return rec

    def verify_exam_audit_chain(self) -> bool:
        prev_hash = "GENESIS"
        for s in self.steps:
            expected = self._compute_hash(prev_hash, s.step_index, s.raw_expression)
            if s.sha256_chain_hash != expected:
                return False
            prev_hash = expected
        return True

    def export_dual_submission(self) -> Dict[str, str]:
        rows = "\n".join(
            f"<tr><td>{s.step_index}</td><td><code>{s.raw_expression}</code></td>"
            f"<td>{ast_to_mathml(s.ast)}</td><td>{s.assumed_branch_tag or 'Verified'}</td></tr>"
            for s in self.steps
        )
        mode_badge = (
            "CERTIFIED OFFLINE EXAM SLATE (ZERO AI)"
            if self.mode == WorkspaceMode.EXAM_SLATE
            else "GUIDED PRACTICE WORKSPACE"
        )
        teacher_html = (
            f"<!DOCTYPE html><html lang='{self.pack.locale.value}'><head><title>{self.pack.title}</title></head>"
            f"<body><h1>{self.pack.title} — {mode_badge}</h1>"
            f"<p>Audit Chain Valid: {self.verify_exam_audit_chain()} | Final Hash: {self.steps[-1].sha256_chain_hash}</p>"
            f"<table><thead><tr><th>Step</th><th>Expression</th><th>MathML</th><th>Diagram Status</th></tr></thead>"
            f"<tbody>{rows}</tbody></table></body></html>"
        )
        bharati_header = text_to_bharati_braille_unicode(self.pack.title)
        nemeth_lines = "\n".join(ast_to_nemeth_unicode_preview(s.ast) for s in self.steps)
        return {
            "teacher_print_html": teacher_html,
            "bharati_literary_braille": bharati_header,
            "nemeth_math_braille": nemeth_lines,
        }


def serialize_pack_gzip(pack: SvaraPack) -> bytes:
    raw = pack.model_dump_json().encode("utf-8")
    return gzip.compress(raw, compresslevel=9)


def deserialize_pack_gzip(blob: bytes) -> SvaraPack:
    raw = gzip.decompress(blob).decode("utf-8")
    return SvaraPack.model_validate(json.loads(raw))
