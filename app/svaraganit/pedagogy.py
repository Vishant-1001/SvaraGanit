"""Answer-blind hints and guidance fading. Re-exports the speech and verification entry points used since v4."""

from __future__ import annotations

from typing import List, Optional

from .leakage import leaks_answer
from .lexicon import LEX
from .models import LocaleCode, ScaffoldStage
from .speech import OutOfSymbolTableError, normalize_vernacular_math_utterance
from .verification import MISCONCEPTION_CODES, check_step_and_diagnose_misconception

HINTS = LEX["hints"]
FALLBACK_CODE = "GENERAL_NON_EQUIVALENT_STEP"


def template_hint(code: str, locale: LocaleCode, level: int = 1) -> str:
    """Reviewed offline hint. Level 1 is a nudge, level 2 names the operation. Neither contains any number."""
    rows = HINTS.get(code, HINTS[FALLBACK_CODE])[locale.value]
    return rows[min(max(level, 1), len(rows)) - 1]


def scrub_answer_leakage(hint_text: str, forbidden_answer_tokens: List[str], locale: LocaleCode, code: str = FALLBACK_CODE, level: int = 1) -> str:
    """Return the hint unchanged, or a number-free template if it states any value equal to a forbidden answer."""
    return template_hint(code, locale, level) if leaks_answer(hint_text, forbidden_answer_tokens) else hint_text


def generate_answer_blind_hint(misconception_code: str, locale: LocaleCode, forbidden_answer_tokens: List[str], candidate_llm_hint: Optional[str] = None, level: int = 1) -> str:
    base = candidate_llm_hint or template_hint(misconception_code, locale, level)
    return scrub_answer_leakage(base, forbidden_answer_tokens, locale, misconception_code, level)


def advance_guidance_fading_stage(current_stage: ScaffoldStage, consecutive_unassisted_passes: int) -> ScaffoldStage:
    """Suggested next stage after observed unassisted success. The learner always chooses whether to accept it."""
    if consecutive_unassisted_passes >= 2 and current_stage != ScaffoldStage.INDEPENDENT:
        return ScaffoldStage(int(current_stage) + 1)
    return current_stage


__all__ = ["HINTS", "MISCONCEPTION_CODES", "OutOfSymbolTableError", "advance_guidance_fading_stage", "check_step_and_diagnose_misconception",
           "generate_answer_blind_hint", "normalize_vernacular_math_utterance", "scrub_answer_leakage", "template_hint"]
