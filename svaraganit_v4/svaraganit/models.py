"""Canonical data contracts for SvaraGanit v5.0 (backward-compatible with v4.0)."""

from __future__ import annotations

from enum import Enum
from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field


class LocaleCode(str, Enum):
    HI = "hi"
    TA = "ta"
    EN = "en"


class WorkspaceMode(str, Enum):
    GUIDED_PRACTICE = "guided_practice"
    EXAM_SLATE = "exam_slate"
    TRANSFER_CHECK = "transfer_check"


class AudioOutputMode(str, Enum):
    SCREEN_READER_NATIVE = "screen_reader_native"
    SELF_VOICING = "self_voicing"


class VerificationTier(str, Enum):
    TIER_1_VERIFIED = "TIER_1_VERIFIED"
    TIER_2_DISCLOSED_AMBIGUITY = "TIER_2_DISCLOSED_AMBIGUITY"
    TIER_3_ABSTAINED = "TIER_3_ABSTAINED"


class ScaffoldStage(int, Enum):
    WORKED_EXAMPLE = 1
    GUIDED_COMPLETION = 2
    INDEPENDENT = 3


NodeKind = Literal["eq", "add", "sub", "mul", "div", "pow", "neg", "sym", "num"]
DomainKind = Literal["algebra", "dc_circuit", "planar_geometry", "data_table"]


class SvaraASTNode(BaseModel):
    node_id: str
    kind: NodeKind
    value: Optional[str] = None
    children: List["SvaraASTNode"] = Field(default_factory=list)
    chunk_label: Optional[Dict[str, str]] = None


SvaraASTNode.model_rebuild()


class SceneNode(BaseModel):
    id: str
    kind: Literal["junction", "vertex", "table_header", "table_cell"]
    label: str
    x_norm: float = Field(default=0.5, ge=0.0, le=1.0)
    y_norm: float = Field(default=0.5, ge=0.0, le=1.0)


class SceneEdge(BaseModel):
    id: str
    kind: Literal["resistor", "battery", "wire", "segment"]
    u: str
    v: str
    symbol: Optional[str] = None
    numeric_value: Optional[float] = None
    unit: Optional[str] = None


class TableCellSpec(BaseModel):
    row_idx: int = Field(ge=0)
    col_idx: int = Field(ge=0)
    row_header: str
    col_header: str
    raw_value: str
    numeric_value: Optional[float] = None
    unit: Optional[str] = None
    row_path: List[str] = Field(default_factory=list)
    col_path: List[str] = Field(default_factory=list)
    missing: bool = False


class DataTableSpec(BaseModel):
    table_id: str
    title: str
    caption: str = ""
    column_headers: List[str]
    row_headers: List[str]
    cells: List[TableCellSpec] = Field(default_factory=list)
    verification_tier: VerificationTier = VerificationTier.TIER_1_VERIFIED
    row_header_names: List[str] = Field(default_factory=list)
    column_paths: List[List[str]] = Field(default_factory=list)
    row_paths: List[List[str]] = Field(default_factory=list)
    issues: List[str] = Field(default_factory=list)
    human_confirmed: bool = False


class ProseGivens(BaseModel):
    symbols: Dict[str, float] = Field(default_factory=dict)
    expected_parallel_pairs: int = 0
    expected_angle_sum_deg: Optional[float] = None
    parallel_groups: List[List[str]] = Field(default_factory=list)
    series_symbols: List[str] = Field(default_factory=list)
    source_text: str = ""


class PixelTopologySummary(BaseModel):
    image_sharpness_score: float = Field(ge=0.0, le=1.0)
    vertex_count: int = Field(ge=0)
    edge_count: int = Field(ge=0)
    connected_components: int = Field(ge=1)
    enclosed_hole_cycles: Optional[int] = Field(default=None, ge=0)
    dangling_endpoints: int = Field(default=0, ge=0)

    @property
    def betti_cycle_rank(self) -> int:
        if self.enclosed_hole_cycles is not None:
            return self.enclosed_hole_cycles
        return max(0, self.edge_count - self.vertex_count + self.connected_components)


class MSEGScene(BaseModel):
    problem_id: str
    domain: DomainKind
    nodes: List[SceneNode] = Field(default_factory=list)
    edges: List[SceneEdge] = Field(default_factory=list)
    verification_tier: VerificationTier = VerificationTier.TIER_3_ABSTAINED
    discordance_reasons: List[str] = Field(default_factory=list)
    human_confirmed: bool = False
    evidence: Dict[str, Any] = Field(default_factory=dict)
    derived_equations: List[str] = Field(default_factory=list)
    readings: List[str] = Field(default_factory=list)


IntentAction = Literal[
    "COMMIT_EXPRESSION",
    "ADD_BOTH_SIDES",
    "SUB_BOTH_SIDES",
    "MUL_BOTH_SIDES",
    "DIV_BOTH_SIDES",
    "INVERT_BOTH_SIDES",
    "SUBSTITUTE_GIVEN",
]


class ASTIntent(BaseModel):
    action: IntentAction
    operand_expr: Optional[str] = None
    target_symbol: Optional[str] = None
    readback_text: str
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    provenance: Literal["deterministic_grammar", "live_genai", "offline_fallback"] = "deterministic_grammar"


class StepRecord(BaseModel):
    step_index: int
    raw_expression: str
    ast: SvaraASTNode
    concise_diff_speech: str
    syllable_estimate: int
    is_mathematically_valid: Optional[bool] = None
    misconception_code: Optional[str] = None
    answer_blind_hint: Optional[str] = None
    assumed_branch_tag: Optional[str] = None
    sha256_chain_hash: Optional[str] = None
    provenance: str = "deterministic"
    kind: Literal["step", "withdraw"] = "step"
    committed_at: Optional[str] = None
    hash_version: int = 1
    basis: Optional[str] = None


class WorkedStep(BaseModel):
    """One line of a fully worked example with a localized reason."""

    expression: str
    reason: str


class PracticeItem(BaseModel):
    """A self-contained item: used for the worked example and for the unassisted transfer task."""

    item_id: str
    problem_statement: str
    allowed_symbols: List[str]
    initial_expression: str
    prose_givens: Dict[str, float] = Field(default_factory=dict)
    relations: List[str] = Field(default_factory=list)
    steps: List[WorkedStep] = Field(default_factory=list)


class SvaraPack(BaseModel):
    schema_version: str = "5.0.0"
    pack_id: str
    title: str
    problem_statement: str = ""
    domain: DomainKind = "algebra"
    locale: LocaleCode
    allowed_symbols: List[str]
    prose_givens: Dict[str, float] = Field(default_factory=dict)
    initial_expression: str
    initial_ast: SvaraASTNode
    scene: Optional[MSEGScene] = None
    data_table: Optional[DataTableSpec] = None
    parallel_resistors: Optional[tuple[float, float]] = None
    forbidden_answer_tokens: List[str] = Field(default_factory=list)
    relations: List[str] = Field(default_factory=list)
    target_symbol: Optional[str] = None
    source_note: str = ""
    diagram_svg: Optional[str] = None
    worked_example: Optional[PracticeItem] = None
    transfer: Optional[PracticeItem] = None


class IS17802CriterionStatus(BaseModel):
    clause_id: str
    wcag_mapping: str
    title: str
    conformance_level: Literal["Supports", "Partially Supports", "Does Not Support", "Not Applicable", "Not Evaluated"]
    verification_method: str
    notes: str


class IS17802ConformanceReport(BaseModel):
    product_name: str = "SvaraGanit v5.0"
    standard: str = "IS 17802 (Part 1: 2021 & Part 2: 2022) / WCAG 2.2 Level AA"
    generated_at_utc: str
    evaluation_scope: str
    criteria: List[IS17802CriterionStatus]
