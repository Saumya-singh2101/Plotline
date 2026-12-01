from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field


ContradictionType = Literal[
    "character_attribute",
    "appearance",
    "relationship",
    "location",
    "timeline",
    "status",
    "world_rule"
]

Severity = Literal[
    "low",
    "medium",
    "high",
    "critical"
]


class NarrativeFact(BaseModel):

    fact_id: str

    entity_id: str

    entity_name: str

    entity_type: str

    attribute: str

    value: str

    chapter_id: UUID

    revision_id: UUID

    chapter_number: int = Field(gt=0)

    supporting_text: str = Field(min_length=1)

    source_type: Literal["explicit", "inferred"]

    confidence: float = Field(ge=0, le=1)


class ContradictionCandidate(BaseModel):

    first_fact: NarrativeFact

    second_fact: NarrativeFact

    contradiction_type: ContradictionType

    reason: str


class Contradiction(BaseModel):

    contradiction_id: str

    entity_name: str

    contradiction_type: ContradictionType

    severity: Severity

    attribute: str

    first_fact: NarrativeFact

    second_fact: NarrativeFact

    explanation: str

    suggested_resolution: str | None = None

    confidence: float = Field(ge=0, le=1)

    requires_review: bool = True


class ContradictionDetectionRequest(BaseModel):

    chapter_id: UUID | None = None

    min_confidence: float = Field(
        default=0.75,
        ge=0,
        le=1
    )

    include_inferred: bool = False

    use_ai_verification: bool = True

    max_results: int = Field(
        default=50,
        ge=1,
        le=200
    )


class ContradictionDetectionResponse(BaseModel):

    story_id: UUID

    facts_analyzed: int = Field(ge=0)

    candidates_detected: int = Field(ge=0)

    contradiction_count: int = Field(ge=0)

    contradictions: list[Contradiction] = Field(
        default_factory=list
    )

    processing_time_seconds: float = Field(
        default=0.0,
        ge=0
    )

    model_used: str | None = None

    warnings: list[str] = Field(
        default_factory=list
    )
