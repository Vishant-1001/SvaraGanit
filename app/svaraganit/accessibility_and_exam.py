"""Accessible HTML for one equation. Also the public import path (since v4) for sessions, exports, Braille and the ACR."""

from __future__ import annotations

import html as html_lib
from typing import Dict

from .acr import generate_is17802_acr_report  # noqa: F401
from .ast_engine import ast_to_mathml, verbalize_ast
from .braille import ast_to_nemeth_unicode_preview, text_to_bharati_braille_unicode  # noqa: F401
from .exports import deserialize_pack_gzip, serialize_pack_gzip  # noqa: F401
from .models import AudioOutputMode, LocaleCode, SvaraASTNode
from .session import DerivationSession, ExamModeLockError, SessionStateError  # noqa: F401


def _render_chunk_tree_nodes(node: SvaraASTNode, locale: LocaleCode, depth: int = 0) -> str:
    """Render recursive expandable disclosure buttons for compound AST chunks."""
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
    Render WCAG 2.2 AA / IS 17802 single-focus roving-button disclosure HTML:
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
