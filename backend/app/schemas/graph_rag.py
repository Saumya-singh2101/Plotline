from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field, model_validator


RetrievalMode = Literal[
    "vector",
    "graph",
    "hybrid"
]


EvidenceType = Literal[
    "vector_chunk",
    "graph_relationship",
    "graph_fact"
]


class GraphRAGRequest(BaseModel):

    query: str = Field(
        min_length=1,
        max_length=2000
    )

    mode: RetrievalMode = "hybrid"

    vector_top_k: int = Field(
        default=5,
        ge=1,
        le=50
    )

    graph_top_k: int = Field(
        default=10,
        ge=1,
        le=50
    )

    max_graph_depth: int = Field(
        default=2,
        ge=1,
        le=3
    )

    context_token_budget: int = Field(
        default=3000,
        ge=256,
        le=8000
    )

    @model_validator(mode="after")
    def validate_query(self):

        self.query = self.query.strip()

        if not self.query:
            raise ValueError(
                "Query cannot be empty"
            )

        return self


class InternalGraphRAGRequest(GraphRAGRequest):

    user_id: UUID

    story_id: UUID

    allowed_revision_ids: list[UUID]


class MatchedEntity(BaseModel):

    entity_id: str

    name: str

    entity_type: str

    normalized_name: str

    revision_id: UUID

    match_score: float = Field(
        ge=0.0,
        le=1.0
    )

    match_method: Literal[
        "exact",
        "alias",
        "fuzzy"
    ]


class QueryUnderstandingResult(BaseModel):

    original_query: str

    normalized_query: str

    matched_entities: list[MatchedEntity] = Field(
        default_factory=list
    )

    warnings: list[str] = Field(
        default_factory=list
    )


class GraphEvidence(BaseModel):

    evidence_id: str

    story_id: UUID

    chapter_id: UUID

    revision_id: UUID

    chapter_number: int = Field(gt=0)

    evidence_type: Literal[
        "graph_relationship",
        "graph_fact"
    ]

    source_entity: str

    predicate: str

    target_value: str

    supporting_text: str = Field(
        min_length=1
    )

    source_type: Literal[
        "explicit",
        "inferred"
    ]

    confidence: float = Field(
        ge=0.0,
        le=1.0
    )

    hop_distance: int = Field(
        default=0,
        ge=0,
        le=3
    )

    rank: int = Field(gt=0)


class HybridEvidence(BaseModel):

    evidence_id: str

    evidence_type: EvidenceType

    story_id: UUID

    chapter_id: UUID

    revision_id: UUID

    chapter_number: int = Field(gt=0)

    text: str = Field(
        min_length=1
    )

    supporting_text: str = Field(
        min_length=1
    )

    vector_rank: int | None = Field(
        default=None,
        gt=0
    )

    graph_rank: int | None = Field(
        default=None,
        gt=0
    )

    vector_similarity: float | None = Field(
        default=None,
        ge=-1.0,
        le=1.0
    )

    graph_confidence: float | None = Field(
        default=None,
        ge=0.0,
        le=1.0
    )

    source_type: Literal[
        "explicit",
        "inferred"
    ] | None = None

    fusion_score: float = Field(
        default=0.0,
        ge=0.0
    )

    rank: int = Field(gt=0)

    start_offset: int | None = Field(
        default=None,
        ge=0
    )

    end_offset: int | None = Field(
        default=None,
        gt=0
    )

    @model_validator(mode="after")
    def validate_offsets(self):

        if (
            self.start_offset is None
        ) != (
            self.end_offset is None
        ):
            raise ValueError(
                "Both source offsets must be provided"
            )

        if (
            self.start_offset is not None
            and self.end_offset <= self.start_offset
        ):
            raise ValueError(
                "Invalid source offsets"
            )

        return self


class GraphRAGCitation(BaseModel):

    citation_id: str

    evidence_id: str

    chapter_id: UUID

    revision_id: UUID

    chapter_number: int

    supporting_text: str


class GraphRAGTimings(BaseModel):

    query_understanding_seconds: float = Field(
        default=0.0,
        ge=0.0
    )

    vector_retrieval_seconds: float = Field(
        default=0.0,
        ge=0.0
    )

    graph_retrieval_seconds: float = Field(
        default=0.0,
        ge=0.0
    )

    fusion_seconds: float = Field(
        default=0.0,
        ge=0.0
    )

    context_construction_seconds: float = Field(
        default=0.0,
        ge=0.0
    )

    generation_seconds: float = Field(
        default=0.0,
        ge=0.0
    )

    total_seconds: float = Field(
        default=0.0,
        ge=0.0
    )


class GraphRAGResponse(BaseModel):

    story_id: UUID

    query: str

    mode: RetrievalMode

    answer: str

    answer_status: Literal[
        "answered",
        "insufficient_evidence"
    ]

    matched_entities: list[MatchedEntity] = Field(
        default_factory=list
    )

    vector_result_count: int = Field(
        default=0,
        ge=0
    )

    graph_result_count: int = Field(
        default=0,
        ge=0
    )

    fused_result_count: int = Field(
        default=0,
        ge=0
    )

    evidence: list[HybridEvidence] = Field(
        default_factory=list
    )

    citations: list[GraphRAGCitation] = Field(
        default_factory=list
    )

    context_token_count: int = Field(
        default=0,
        ge=0
    )

    model_used: str | None = None

    timings: GraphRAGTimings = Field(
        default_factory=GraphRAGTimings
    )

    warnings: list[str] = Field(
        default_factory=list
    )
