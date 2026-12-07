"""Bounded, Schema-Validated GenAI Gateway with Zero Unapproved Spend and Deterministic Offline Fallback."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any, Dict, List, Optional

from .extractors import extract_prose_givens
from .models import ASTIntent, DomainKind, LocaleCode, MSEGScene, ProseGivens, SceneEdge, SceneNode
from .pedagogy import (
    OutOfSymbolTableError,
    generate_answer_blind_hint,
    normalize_vernacular_math_utterance,
)


class GenAIGateway:
    """
    Bounded neuro-symbolic GenAI adapter satisfying Part I Section 2.E & 2.H:
      - Never incurs unapproved API charges (`allow_live_api` defaults to False unless explicitly opted-in with GEMINI_API_KEY).
      - Enforces strict Pydantic schema validation, confidence thresholds, symbol-table checks, and answer-leakage scrubbing.
      - Labels every output transparently with exact provenance (`live_genai` vs `offline_fallback` / `deterministic_grammar`).
    """

    def __init__(
        self,
        allow_live_api: bool = False,
        model_name: str = "gemini-2.5-flash",
        min_confidence: float = 0.75,
        timeout_sec: float = 6.0,
    ) -> None:
        self.allow_live_api = allow_live_api
        self.model_name = model_name
        self.min_confidence = min_confidence
        self.timeout_sec = timeout_sec

    @property
    def live_api_available(self) -> bool:
        return bool(self.allow_live_api and os.environ.get("GEMINI_API_KEY"))

    def _call_gemini_json(self, system_prompt: str, user_payload: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        if not self.live_api_available:
            return None
        api_key = os.environ["GEMINI_API_KEY"]
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model_name}:generateContent?key={api_key}"
        body = {
            "systemInstruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": json.dumps(user_payload, ensure_ascii=False)}]}],
            "generationConfig": {
                "temperature": 0.0,
                "responseMimeType": "application/json",
            },
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout_sec) as resp:
                raw = json.loads(resp.read().decode("utf-8"))
                cand_text = raw["candidates"][0]["content"]["parts"][0]["text"]
                return json.loads(cand_text)
        except (urllib.error.URLError, KeyError, IndexError, json.JSONDecodeError, TimeoutError):
            return None

    def resolve_spoken_intent(
        self,
        utterance: str,
        locale: LocaleCode,
        current_expression: str,
        allowed_symbols: List[str],
        prose_givens: Optional[Dict[str, float]] = None,
        mock_genai_payload_for_eval: Optional[Dict[str, Any]] = None,
    ) -> ASTIntent:
        """
        1) First tries deterministic 0ms trilingual spoken-math grammar (`provenance="deterministic_grammar"`).
        2) On colloquial phrasing outside grammar, queries constrained GenAI JSON (`ASTIntent`) and validates
           confidence >= min_confidence AND strict `allowed_symbols` whitelist!
        """
        try:
            return normalize_vernacular_math_utterance(utterance, allowed_symbols)
        except OutOfSymbolTableError as det_err:
            raw_json = mock_genai_payload_for_eval
            if raw_json is None:
                sys_prompt = (
                    "Convert the learner's spoken math utterance into strict JSON matching ASTIntent: "
                    '{"action": "COMMIT_EXPRESSION|ADD_BOTH_SIDES|SUB_BOTH_SIDES|MUL_BOTH_SIDES|DIV_BOTH_SIDES|INVERT_BOTH_SIDES|SUBSTITUTE_GIVEN", '
                    '"operand_expr": "string or null", "target_symbol": "string or null", '
                    '"readback_text": "short confirmation string", "confidence": 0.0-1.0}. '
                    "ONLY use symbols from allowed_symbols. Never invent variables or solve the final answer."
                )
                raw_json = self._call_gemini_json(
                    sys_prompt,
                    {
                        "utterance": utterance,
                        "locale": locale.value,
                        "current_expression": current_expression,
                        "allowed_symbols": allowed_symbols,
                        "known_givens": list((prose_givens or {}).keys()),
                    },
                )

            if raw_json is None:
                raise det_err

            intent = ASTIntent.model_validate({**raw_json, "provenance": "live_genai"})
            if intent.confidence < self.min_confidence:
                raise OutOfSymbolTableError(
                    f"GenAI intent confidence ({intent.confidence:.2f}) below safety threshold ({self.min_confidence:.2f}); please clarify or use 4-Tile Action Bar."
                )

            # Enforce deterministic symbol-table guard on GenAI output!
            from .ast_engine import sanitize_math_expression

            if intent.operand_expr is not None:
                intent.operand_expr = sanitize_math_expression(intent.operand_expr, allowed_symbols=allowed_symbols)
            if intent.target_symbol is not None and intent.target_symbol.upper() != "ALL":
                if intent.target_symbol not in allowed_symbols:
                    raise OutOfSymbolTableError(
                        f"GenAI proposed out-of-table target_symbol {intent.target_symbol!r}."
                    )
            return intent

    def propose_scene_from_prose(
        self,
        problem_id: str,
        problem_text: str,
        domain: DomainKind,
        mock_genai_scene_for_eval: Optional[Dict[str, Any]] = None,
    ) -> tuple[ProseGivens, MSEGScene, str]:
        """
        Extract Path A ProseGivens deterministically and propose Path C MSEGScene (via live GenAI when enabled,
        or deterministic structural synthesis tagged `offline_fallback`), ready for 3-Way Concordance verification.
        """
        givens = extract_prose_givens(problem_text)
        raw_scene = mock_genai_scene_for_eval
        if raw_scene is None and self.live_api_available:
            sys_prompt = (
                "Extract a topological MSEGScene JSON with nodes [{id, kind, label}] and edges "
                "[{id, kind, u, v, symbol, numeric_value, unit}] for domain dc_circuit or planar_geometry."
            )
            raw_scene = self._call_gemini_json(
                sys_prompt,
                {"problem_id": problem_id, "domain": domain, "problem_text": problem_text},
            )

        if raw_scene is not None:
            scene = MSEGScene.model_validate(raw_scene)
            return givens, scene, "live_genai"

        # Deterministic offline structural scene proposal from extracted prose givens
        if domain == "dc_circuit" and givens.symbols:
            v_val = givens.symbols.get("V", 12.0)
            r_items = sorted((k, val) for k, val in givens.symbols.items() if k.startswith("R"))
            if givens.expected_parallel_pairs >= 1 and len(r_items) >= 3:
                nodes = [
                    SceneNode(id="A", kind="junction", label="Junction A"),
                    SceneNode(id="B", kind="junction", label="Split Junction B"),
                    SceneNode(id="C", kind="junction", label="Return Junction C"),
                ]
                edges = [
                    SceneEdge(id="E_V", kind="battery", u="A", v="C", symbol="V", numeric_value=v_val, unit="V"),
                    SceneEdge(id="E_R1", kind="resistor", u="A", v="B", symbol=r_items[0][0], numeric_value=r_items[0][1], unit="ohm"),
                    SceneEdge(id="E_R2", kind="resistor", u="B", v="C", symbol=r_items[1][0], numeric_value=r_items[1][1], unit="ohm"),
                    SceneEdge(id="E_R3", kind="resistor", u="B", v="C", symbol=r_items[2][0], numeric_value=r_items[2][1], unit="ohm"),
                ]
                return givens, MSEGScene(problem_id=problem_id, domain="dc_circuit", nodes=nodes, edges=edges), "offline_fallback"
            if len(r_items) >= 2:
                nodes = [SceneNode(id=f"N{i}", kind="junction", label=f"Node {i}") for i in range(len(r_items) + 1)]
                edges = [SceneEdge(id="E_V", kind="battery", u=nodes[-1].id, v=nodes[0].id, symbol="V", numeric_value=v_val, unit="V")]
                for idx, (rk, rv) in enumerate(r_items):
                    edges.append(SceneEdge(id=f"E_{rk}", kind="resistor", u=nodes[idx].id, v=nodes[idx + 1].id, symbol=rk, numeric_value=rv, unit="ohm"))
                return givens, MSEGScene(problem_id=problem_id, domain="dc_circuit", nodes=nodes, edges=edges), "offline_fallback"

        if domain == "planar_geometry":
            nodes = [
                SceneNode(id="A", kind="vertex", label="Vertex A"),
                SceneNode(id="B", kind="vertex", label="Vertex B"),
                SceneNode(id="C", kind="vertex", label="Vertex C"),
            ]
            edges = [
                SceneEdge(id="AB", kind="segment", u="A", v="B", symbol="AB", numeric_value=givens.symbols.get("AB")),
                SceneEdge(id="BC", kind="segment", u="B", v="C", symbol="BC", numeric_value=givens.symbols.get("BC")),
                SceneEdge(id="CA", kind="segment", u="C", v="A", symbol="CA", numeric_value=givens.symbols.get("CA")),
            ]
            return givens, MSEGScene(problem_id=problem_id, domain="planar_geometry", nodes=nodes, edges=edges), "offline_fallback"

        return givens, MSEGScene(problem_id=problem_id, domain=domain), "offline_fallback"

    def generate_validated_hint(
        self,
        misconception_code: str,
        locale: LocaleCode,
        forbidden_answer_tokens: List[str],
        candidate_llm_hint: Optional[str] = None,
    ) -> tuple[str, str]:
        """
        Naturalize Socratic hint via GenAI when enabled (NEVER passing final answer to prompt!),
        then pass output through deterministic Trilingual + Rational Answer-Leakage Scrubber.
        """
        raw_hint = candidate_llm_hint
        prov = "live_genai" if candidate_llm_hint is not None else "offline_fallback"
        if raw_hint is None and self.live_api_available:
            sys_prompt = (
                'Return JSON {"hint": "..."} with a concise (<=25 words) Socratic question in the target locale '
                "addressing the given misconception_code. Do NOT compute or reveal any numeric answer."
            )
            res = self._call_gemini_json(
                sys_prompt,
                {"misconception_code": misconception_code, "locale": locale.value},
            )
            if res and isinstance(res.get("hint"), str):
                raw_hint = res["hint"]
                prov = "live_genai"

        safe_hint = generate_answer_blind_hint(
            misconception_code=misconception_code,
            locale=locale,
            forbidden_answer_tokens=forbidden_answer_tokens,
            candidate_llm_hint=raw_hint,
        )
        return safe_hint, prov
