from uuid import UUID

from pydantic import BaseModel, Field


class TraversalRelationship(BaseModel):

    claim_id: str

    story_id: UUID

    chapter_id: UUID

    revision_id: UUID

    chapter_number: int = Field(gt=0)

    source_entity_id: str

    source_name: str

    target_entity_id: str

    target_name: str

    relationship_type: str

    supporting_text: str = Field(min_length=1)

    source_type: str

    confidence: float = Field(ge=0, le=1)


class TraversalResult(BaseModel):

    seed_entity_ids: list[str]

    visited_entity_ids: list[str]

    relationship_count: int = Field(ge=0)

    max_depth_reached: int = Field(ge=0, le=3)

    evidence_ids: list[str]

    warnings: list[str] = Field(
        default_factory=list
    )
