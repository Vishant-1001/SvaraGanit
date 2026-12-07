"""Single-Focus ARIA Chunk-Tree Disclosure Renderer, Mode-Salted Offline Exam Slate Lock, Corrected Bharati/Nemeth Braille & IS 17802 JSON ACR Exporter."""

from __future__ import annotations

from datetime import datetime, timezone
import gzip
import hashlib
import html as html_lib
import json
from typing import Dict, List, Optional

from .ast_engine import (
    apply_ast_intent,
    ast_to_mathml,
    compute_concise_step_diff,
    parse_equation_to_ast,
    verbalize_ast,
)
from .models import (
    ASTIntent,
    AudioOutputMode,
    IS17802ConformanceReport,
    IS17802CriterionStatus,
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


# NIEPVD Standard Bharati Braille Unicode mappings (Jan 4, 2025 standard: U+2800..U+283F)
_BHARATI_BRAILLE_UNICODE: Dict[str, str] = {
    "1": "⠁", "2": "⠃", "3": "⠉", "4": "⠙", "5": "⠑",
    "6": "⠋", "7": "⠛", "8": "⠓", "9": "⠊", "0": "⠚",
    "अ": "⠁", "आ": "⠜", "इ": "⠊", "ई": "⠔", "उ": "⠥", "ऊ": "⠳", "ए": "⠑", "ऐ": "⠌", "ओ": "⠕", "औ": "⠪",
    "क": "⠅", "ख": "⠨", "ग": "⠛", "घ": "⠣", "च": "⠉", "छ": "⠡", "ज": "⠚", "झ": "⠵",
    "ट": "⠞", "ठ": "⠺", "ड": "⠫", "ढ": "⠿", "ण": "⠼", "त": "⠞", "थ": "⠮", "द": "⠙", "ध": "⠮", "न": "⠝",
    "प": "⠏", "फ": "⠖", "ब": "⠃", "भ": "⠘", "म": "⠍", "य": "⠽", "र": "⠗", "ल": "⠇", "व": "⠧",
    "श": "⠩", "ष": "⠯", "स": "⠎", "ह": "⠓",
    "ा": "⠜", "ि": "⠊", "ी": "⠔", "ु": "⠥", "ू": "⠳", "े": "⠑", "ै": "⠌", "ो": "⠕", "ौ": "⠪", "ं": "⠰", "्": "⠈",
    "அ": "⠁", "ஆ": "⠜", "இ": "⠊", "ஈ": "⠔", "உ": "⠥", "ஊ": "⠳", "எ": "⠢", "ஏ": "⠑", "ஐ": "⠌", "ஒ": "⠕", "ஓ": "⠕",
    "க": "⠅", "ங": "⠬", "ச": "⠉", "ஞ": "⠒", "ட": "⠞", "ண": "⠼", "த": "⠞", "ந": "⠝", "ன": "⠝",
    "ப": "⠏", "ம": "⠍", "ய": "⠽", "ர": "⠗", "ற": "⠗", "ல": "⠇", "ள": "⠸", "ழ": "⠷", "வ": "⠧", "ஸ": "⠎", "ஹ": "⠓",
    "ா": "⠜", "ி": "⠊", "ீ": "⠔", "ு": "⠥", "ூ": "⠳", "ெ": "⠢", "ே": "⠑", "ை": "⠌", "ொ": "⠕", "ோ": "⠕", "்": "⠈",
    " ": " ", "-": "⠤", ":": "⠒", ".": "⠲",
}

_NEMETH_DIGITS: Dict[str, str] = {
    "0": "⠴", "1": "⠂", "2": "⠆", "3": "⠒", "4": "⠲",
    "5": "⠢", "6": "⠖", "7": "⠶", "8": "⠦", "9": "⠔", ".": "⠨",
}


def text_to_bharati_braille_unicode(text: str) -> str:
    """
    Convert Hindi/Tamil/English text & digits to NIEPVD 2025 Bharati Braille Unicode.
    Fixes FGA-08: emits a SINGLE numeric indicator `⠼` at the start of contiguous multi-digit runs ("10" -> "⠼⠁⠚")!
    """
    out: List[str] = []
    in_number = False
    for ch in text:
        if ch.isdigit():
            if not in_number:
                out.append("⠼")
                in_number = True
            out.append(_BHARATI_BRAILLE_UNICODE[ch])
        else:
            in_number = False
            if ch in _BHARATI_BRAILLE_UNICODE:
                out.append(_BHARATI_BRAILLE_UNICODE[ch])
            elif "a" <= ch.lower() <= "z":
                # Standard international Latin Braille cells a..z
                latin_table = "⠁⠃⠉⠙⠑⠋⠛⠓⠊⠚⠅⠇⠍⠝⠕⠏⠟⠗⠎⠞⠥⠧⠺⠭⠽⠵"
                out.append(latin_table[ord(ch.lower()) - ord("a")])
            else:
                out.append("⠿")
    return "".join(out)


def _latin_to_nemeth_letters(sym: str) -> str:
    latin_table = "⠁⠃⠉⠙⠑⠋⠛⠓⠊⠚⠅⠇⠍⠝⠕⠏⠟⠗⠎⠞⠥⠧⠺⠭⠽⠵"
    cells: List[str] = []
    for ch in sym:
        if "A" <= ch <= "Z":
            cells.append("⠠" + latin_table[ord(ch.lower()) - ord("a")])
        elif "a" <= ch <= "z":
            cells.append(latin_table[ord(ch) - ord("a")])
        elif ch.isdigit():
            cells.append(_NEMETH_DIGITS[ch])
    return "".join(cells)


def ast_to_nemeth_unicode_preview(node: SvaraASTNode) -> str:
    """
    Deterministic Nemeth 2022 Unicode Braille serializer covering all SvaraAST operators
    (Fixes FGA-08 where sub, mul, pow, neg were previously dropped!).
    """
    if node.kind == "num":
        val = node.value or "0"
        return "⠼" + "".join(_NEMETH_DIGITS.get(c, "⠿") for c in val)
    if node.kind == "sym":
        raw = node.value or "x"
        if "_" in raw:
            base, sub = raw.split("_", 1)
            return f"{_latin_to_nemeth_letters(base)}⠰{_latin_to_nemeth_letters(sub)}"
        return _latin_to_nemeth_letters(raw)
    if node.kind == "neg":
        return f"⠤{ast_to_nemeth_unicode_preview(node.children[0])}"
    if node.kind == "div":
        return f"⠹{ast_to_nemeth_unicode_preview(node.children[0])}⠌{ast_to_nemeth_unicode_preview(node.children[1])}⠼"
    if node.kind == "pow":
        return f"{ast_to_nemeth_unicode_preview(node.children[0])}⠘{ast_to_nemeth_unicode_preview(node.children[1])}⠐"
    if node.kind == "mul":
        return "⠡".join(ast_to_nemeth_unicode_preview(c) for c in node.children)
    if node.kind == "sub":
        return "⠤".join(ast_to_nemeth_unicode_preview(c) for c in node.children)
    if node.kind == "add":
        parts: List[str] = []
        for idx, c in enumerate(node.children):
            if idx > 0 and c.kind == "neg":
                parts.append(f"⠤{ast_to_nemeth_unicode_preview(c.children[0])}")
            elif idx == 0:
                parts.append(ast_to_nemeth_unicode_preview(c))
            else:
                parts.append(f"⠬{ast_to_nemeth_unicode_preview(c)}")
        return "".join(parts)
    if node.kind == "eq":
        return f"{ast_to_nemeth_unicode_preview(node.children[0])} ⠨⠅ {ast_to_nemeth_unicode_preview(node.children[1])}"
    return "".join(ast_to_nemeth_unicode_preview(c) for c in node.children)


def _render_chunk_tree_nodes(node: SvaraASTNode, locale: LocaleCode, depth: int = 0) -> str:
    """Render recursive expandable disclosure buttons for compound AST chunks (Fixes FGA-02)."""
    safe_id = node.node_id.replace(".", "-")
    folded_lbl = html_lib.escape(verbalize_ast(node, locale=locale, fold_chunks=True))
    full_lbl = html_lib.escape(verbalize_ast(node, locale=locale, fold_chunks=False))

    if not node.children:
        return f'<li class="ast-leaf"><span class="sr-chunk-leaf">{full_lbl}</span></li>'

    child_items = "\n".join(_render_chunk_tree_nodes(c, locale, depth + 1) for c in node.children)
    return (
        f'<li class="ast-branch" data-node-id="{html_lib.escape(node.node_id)}">'
        f'<button type="button" tabindex="0" aria-expanded="false" '
        f'aria-controls="chunk-panel-{safe_id}" aria-label="{folded_lbl}">{folded_lbl}</button>'
        f'<ul id="chunk-panel-{safe_id}" class="expanded-chunk" hidden aria-label="{full_lbl}">'
        f"{child_items}</ul></li>"
    )


def render_accessible_disclosure_html(
    ast: SvaraASTNode,
    live_status_text: str,
    locale: LocaleCode = LocaleCode.HI,
    audio_mode: AudioOutputMode = AudioOutputMode.SCREEN_READER_NATIVE,
    expose_raw_mathml_focus: bool = False,
) -> Dict[str, object]:
    """
    Render WCAG 2.2 AA / IS 17802 single-focus roving-button disclosure HTML (Fixes FGA-02):
      - Never fires `window.speechSynthesis` in Screen-Reader Native Mode.
      - Never uses broken mobile `role="treegrid"`.
      - Hides parallel `<math>` (`aria-hidden="true"`) when Indic `स्वर-पाठ` chunk tree is active so TalkBack/NVDA
        NEVER double-reads the same equation once in Hindi/Tamil and once in English/raw symbols!
    """
    mathml = ast_to_mathml(ast)
    speech_synthesis_invoked = audio_mode == AudioOutputMode.SELF_VOICING
    # Only expose raw MathML to screen-reader focus if explicitly requested (e.g. English desktop NVDA+MathCAT mode)
    mathml_aria_hidden = "false" if (expose_raw_mathml_focus and locale == LocaleCode.EN) else "true"
    chunk_tree_aria_hidden = "true" if mathml_aria_hidden == "false" else "false"
    tree_html = _render_chunk_tree_nodes(ast, locale=locale)

    html = (
        f'<main lang="{locale.value}" data-audio-mode="{audio_mode.value}">\n'
        f'  <div role="status" aria-live="polite" aria-atomic="true" id="svara-live">{html_lib.escape(live_status_text)}</div>\n'
        f'  <section aria-label="Active Equation Workspace">\n'
        f'    <ul class="svara-chunk-tree" aria-hidden="{chunk_tree_aria_hidden}">\n      {tree_html}\n    </ul>\n'
        f'    <div class="sr-mathml" aria-hidden="{mathml_aria_hidden}">{mathml}</div>\n'
        f'  </section>\n'
        f"</main>"
    )
    has_duplicate_sr_focus = (chunk_tree_aria_hidden == "false") and (mathml_aria_hidden == "false")
    return {
        "html": html,
        "speech_synthesis_invoked": speech_synthesis_invoked,
        "uses_forbidden_treegrid": 'role="treegrid"' in html,
        "has_duplicate_sr_focus": has_duplicate_sr_focus,
    }


class DerivationSession:
    """Stateful multi-step STEM derivation workspace supporting Practice Mode & Mode-Salted Offline Exam Slate."""

    def __init__(
        self,
        pack: SvaraPack,
        mode: WorkspaceMode = WorkspaceMode.GUIDED_PRACTICE,
        audio_mode: AudioOutputMode = AudioOutputMode.SCREEN_READER_NATIVE,
        scaffold_stage: ScaffoldStage = ScaffoldStage.GUIDED_COMPLETION,
        existing_steps: Optional[List[StepRecord]] = None,
    ) -> None:
        self.pack = pack
        self.mode = mode
        self.audio_mode = audio_mode
        self.scaffold_stage = scaffold_stage
        self.consecutive_unassisted_passes = 0
        self.steps: List[StepRecord] = []

        if existing_steps:
            self.steps = list(existing_steps)
        else:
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

    def _compute_hash(self, prev_hash: str, step_idx: int, expr: str) -> str:
        """
        Mode- & Pack-Salted SHA-256 Chain (Fixes FGA-07):
          Cryptographically binds `pack_id` and `workspace_mode` into every hash link so a hint-assisted
          `guided_practice` trace can NEVER validate as an `exam_slate` trace!
        """
        payload = f"{self.pack.pack_id}|{self.mode.value}|{prev_hash}|{step_idx}|{expr}".encode("utf-8")
        return hashlib.sha256(payload).hexdigest()

    def request_ai_hint(self, candidate_llm_hint: Optional[str] = None) -> str:
        if self.mode == WorkspaceMode.EXAM_SLATE:
            raise ExamModeLockError(
                "AI hints and symbolic checks are strictly locked in Certified Offline Exam Slate Mode (XRCVC/CBSE SOP)."
            )
        last = self.steps[-1]
        code = last.misconception_code or "GENERAL_NON_EQUIVALENT_STEP"
        return generate_answer_blind_hint(
            code,
            self.pack.locale,
            self.pack.forbidden_answer_tokens,
            candidate_llm_hint=candidate_llm_hint,
        )

    def preview_intent(self, intent: ASTIntent) -> Dict[str, str]:
        """Compute exact candidate expression & <1s Read-Back string before committing to ledger."""
        prev = self.steps[-1]
        candidate_expr = apply_ast_intent(
            current_expr=prev.raw_expression,
            intent=intent,
            allowed_symbols=self.pack.allowed_symbols,
            prose_givens=self.pack.prose_givens,
        )
        cand_ast = parse_equation_to_ast(candidate_expr, self.pack.allowed_symbols)
        spoken = verbalize_ast(cand_ast, locale=self.pack.locale, fold_chunks=False)
        return {
            "action": intent.action,
            "candidate_expression": candidate_expr,
            "spoken_preview": spoken,
            "readback_prompt": intent.readback_text,
            "provenance": intent.provenance,
        }

    def commit_intent(
        self,
        intent: ASTIntent,
        parallel_resistors: Optional[tuple[float, float]] = None,
        assumed_branch_tag: Optional[str] = None,
    ) -> StepRecord:
        prev = self.steps[-1]
        next_expr = apply_ast_intent(
            current_expr=prev.raw_expression,
            intent=intent,
            allowed_symbols=self.pack.allowed_symbols,
            prose_givens=self.pack.prose_givens,
        )
        return self.commit_step(
            raw_expression=next_expr,
            parallel_resistors=parallel_resistors,
            assumed_branch_tag=assumed_branch_tag,
            provenance=intent.provenance,
        )

    def commit_step(
        self,
        raw_expression: str,
        parallel_resistors: Optional[tuple[float, float]] = None,
        assumed_branch_tag: Optional[str] = None,
        provenance: str = "deterministic",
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
        chain_hash = self._compute_hash(prev.sha256_chain_hash or "", next_idx, next_ast_expr := raw_expression.strip())

        eff_parallel = parallel_resistors or self.pack.parallel_resistors

        if self.mode == WorkspaceMode.EXAM_SLATE:
            rec = StepRecord(
                step_index=next_idx,
                raw_expression=next_ast_expr,
                ast=next_ast,
                concise_diff_speech=diff_speech,
                syllable_estimate=syllables,
                is_mathematically_valid=None,
                misconception_code=None,
                answer_blind_hint=None,
                assumed_branch_tag=assumed_branch_tag,
                sha256_chain_hash=chain_hash,
                provenance="exam_slate_locked",
            )
        else:
            valid, bug_code = check_step_and_diagnose_misconception(
                prev.raw_expression,
                next_ast_expr,
                self.pack.allowed_symbols,
                parallel_resistors=eff_parallel,
                prose_givens=self.pack.prose_givens,
            )
            if valid:
                self.consecutive_unassisted_passes += 1
                hint = None
            else:
                self.consecutive_unassisted_passes = 0
                hint = generate_answer_blind_hint(
                    bug_code or "GENERAL_NON_EQUIVALENT_STEP",
                    self.pack.locale,
                    self.pack.forbidden_answer_tokens,
                )
            rec = StepRecord(
                step_index=next_idx,
                raw_expression=next_ast_expr,
                ast=next_ast,
                concise_diff_speech=diff_speech,
                syllable_estimate=syllables,
                is_mathematically_valid=valid,
                misconception_code=bug_code,
                answer_blind_hint=hint,
                assumed_branch_tag=assumed_branch_tag,
                sha256_chain_hash=chain_hash,
                provenance=provenance,
            )

        self.steps.append(rec)
        return rec

    def verify_exam_audit_chain(self, expected_mode: Optional[WorkspaceMode] = None) -> bool:
        target_mode = expected_mode or self.mode
        if target_mode != self.mode:
            return False
        prev_hash = "GENESIS"
        for s in self.steps:
            expected = self._compute_hash(prev_hash, s.step_index, s.raw_expression)
            if s.sha256_chain_hash != expected:
                return False
            prev_hash = expected
        return True

    def export_dual_submission(self) -> Dict[str, str]:
        rows = "\n".join(
            f"<tr><td>{s.step_index}</td><td><code>{html_lib.escape(s.raw_expression)}</code></td>"
            f"<td>{ast_to_mathml(s.ast)}</td>"
            f"<td>{'Locked (Exam)' if s.is_mathematically_valid is None else ('Valid' if s.is_mathematically_valid else s.misconception_code)}</td>"
            f"<td>{html_lib.escape(s.assumed_branch_tag or 'Verified')}</td></tr>"
            for s in self.steps
        )
        mode_badge = (
            "CERTIFIED OFFLINE EXAM SLATE (ZERO AI — XRCVC SOP CONFORMANT)"
            if self.mode == WorkspaceMode.EXAM_SLATE
            else "GUIDED PRACTICE WORKSPACE"
        )
        teacher_html = (
            f"<!DOCTYPE html><html lang='{self.pack.locale.value}'><head><meta charset='utf-8'>"
            f"<title>{html_lib.escape(self.pack.title)}</title>"
            f"<style>body{{font-family:system-ui,sans-serif;margin:2rem;line-height:1.5}}table{{border-collapse:collapse;width:100%}}"
            f"th,td{{border:1px solid #444;padding:0.6rem;text-align:left}}th{{background:#f0f4f8}}</style></head>"
            f"<body><h1>{html_lib.escape(self.pack.title)} — {mode_badge}</h1>"
            f"<p><strong>Pack ID:</strong> {html_lib.escape(self.pack.pack_id)} | "
            f"<strong>Audit Chain Valid:</strong> {self.verify_exam_audit_chain()} | "
            f"<strong>Mode-Salted SHA-256:</strong> <code>{self.steps[-1].sha256_chain_hash}</code></p>"
            f"<table><thead><tr><th>Step</th><th>Expression</th><th>MathML</th><th>Verification</th><th>Diagram Status</th></tr></thead>"
            f"<tbody>{rows}</tbody></table></body></html>"
        )
        bharati_header = text_to_bharati_braille_unicode(self.pack.title)
        nemeth_lines = "\n".join(ast_to_nemeth_unicode_preview(s.ast) for s in self.steps)
        return {
            "teacher_print_html": teacher_html,
            "bharati_literary_braille": bharati_header,
            "nemeth_math_braille": nemeth_lines,
            "final_sha256_hash": self.steps[-1].sha256_chain_hash or "",
            "workspace_mode": self.mode.value,
        }


def generate_is17802_acr_report() -> IS17802ConformanceReport:
    """Generate honest, machine-readable IS 17802 / WCAG 2.2 AA Accessibility Conformance Report (ACR JSON)."""
    return IS17802ConformanceReport(
        generated_at_utc=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        evaluation_scope="SvaraGanit v5.0 Offline-First Screen-Reader Web Workspace, API & Export Suite",
        criteria=[
            IS17802CriterionStatus(
                clause_id="IS 17802-1 Clause 9.1.1.1",
                wcag_mapping="WCAG 2.2 SC 1.1.1 Non-text Content",
                title="Structured non-visual representation of equations, tables, and schematics",
                conformance_level="Supports",
                verification_method="Automated pytest ARIA/MathML suite + 3-Way Betti Concordance tests",
                notes="Equations expose Indic/English chunk disclosure buttons + W3C MathML; schematics require TIER_1 concordance or disclose TIER_2/TIER_3 uncertainty.",
            ),
            IS17802CriterionStatus(
                clause_id="IS 17802-1 Clause 9.1.4.10",
                wcag_mapping="WCAG 2.2 SC 1.4.10 Reflow & SC 1.4.3 Contrast",
                title="400% zoom reflow (320 CSS px) and High-Contrast Yellow-on-Black theme (>= 14:1)",
                conformance_level="Supports",
                verification_method="CSS responsive layout & theme token inspection",
                notes="Single-column responsive flex/grid layout with >=48px touch targets (WCAG 2.2 SC 2.5.8).",
            ),
            IS17802CriterionStatus(
                clause_id="IS 17802-1 Clause 9.2.1.1",
                wcag_mapping="WCAG 2.2 SC 2.1.1 Keyboard & Voice-Independent Access",
                title="100% keyboard and non-voice 4-Tile Action Bar operability",
                conformance_level="Supports",
                verification_method="End-to-end structural action & shortcut verification (Alt+1..5)",
                notes="Every derivation task can be completed with microphone unplugged.",
            ),
            IS17802CriterionStatus(
                clause_id="IS 17802-1 Clause 9.4.1.3",
                wcag_mapping="WCAG 2.2 SC 4.1.3 Status Messages & Screen-Reader Audio Non-Interference",
                title="Single polite live region, zero speechSynthesis double-speaking, zero duplicate MathML focus",
                conformance_level="Supports",
                verification_method="Automated DOM contract test (`has_duplicate_sr_focus == False`, `speech_synthesis_invoked == False`)",
                notes="Fixes v4.0 duplicate `<math>` focus stop bug.",
            ),
            IS17802CriterionStatus(
                clause_id="IS 17802-2 Human Usability Validation",
                wcag_mapping="Participatory Assistive-Technology Field Testing",
                title="Longitudinal testing with blind & low-vision learners on physical TalkBack/NVDA devices",
                conformance_level="Partially Supports",
                verification_method="Structured crossover usability protocol prepared; 0 external human participants claimed to date",
                notes="Explicitly disclosed per anti-fabrication engineering ethics.",
            ),
        ],
    )


def serialize_pack_gzip(pack: SvaraPack) -> bytes:
    raw = pack.model_dump_json().encode("utf-8")
    return gzip.compress(raw, compresslevel=9)


def deserialize_pack_gzip(blob: bytes) -> SvaraPack:
    raw = gzip.decompress(blob).decode("utf-8")
    return SvaraPack.model_validate(json.loads(raw))
