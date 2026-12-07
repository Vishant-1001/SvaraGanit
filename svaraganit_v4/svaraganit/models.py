"""Canonical data contracts for SvaraGanit v4.0 (Server & Client shared schema)."""

from __future__ import annotations

from enum import Enum
from typing import Dict, List, Literal, Optional
from pydantic import BaseModel, Field


class LocaleCode(str, Enum):
    HI = "hi"
    TA = "ta"
    EN = "en"


class WorkspaceMode(str, Enum):
    GUIDED_PRACTICE = "guided_practice"
    EXAM_SLATE = "exam_slate"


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


class ProseGivens(BaseModel):
    symbols: Dict[str, float] = Field(default_factory=dict)
    expected_parallel_pairs: int = 0
    expected_angle_sum_deg: Optional[float] = None


class PixelTopologySummary(BaseModel):
    image_sharpness_score: float = Field(ge=0.0, le=1.0)
    vertex_count: int = Field(ge=0)
    edge_count: int = Field(ge=0)
    connected_components: int = Field(ge=1)

    @property
    def betti_cycle_rank(self) -> int:
        return max(0, self.edge_count - self.vertex_count + self.connected_components)


class MSEGScene(BaseModel):
    problem_id: str
    domain: Literal["algebra", "dc_circuit", "planar_geometry", "data_table"]
    nodes: List[SceneNode] = Field(default_factory=list)
    edges: List[SceneEdge] = Field(default_factory=list)
    verification_tier: VerificationTier = VerificationTier.TIER_3_ABSTAINED
    discordance_reasons: List[str] = Field(default_factory=list)


class ASTIntent(BaseModel):
    action: Literal[
        "COMMIT_EXPRESSION",
        "ADD_BOTH_SIDES",
        "SUB_BOTH_SIDES",
        "MUL_BOTH_SIDES",
        "DIV_BOTH_SIDES",
        "INVERT_BOTH_SIDES",
        "SUBSTITUTE_GIVEN",
    ]
    operand_expr: Optional[str] = None
    target_symbol: Optional[str] = None
    readback_text: str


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


class SvaraPack(BaseModel):
    schema_version: str = "4.0.0"
    pack_id: str
    title: str
    locale: LocaleCode
    allowed_symbols: List[str]
    initial_expression: str
    initial_ast: SvaraASTNode
    scene: Optional[MSEGScene] = None
    forbidden_answer_tokens: List[str] = Field(default_factory=list)
