from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.relationships import EntityType


class ResolvedEntity(BaseModel):

    canonical_name: str = Field(min_length=1)

    normalized_name: str = Field(min_length=1)

    entity_type: EntityType

    aliases: list[str] = Field(
        default_factory=list
    )

    original_names: list[str] = Field(
        default_factory=list
    )

    description: str | None = None


class EntityMatch(BaseModel):

    original_name: str

    canonical_name: str

    entity_type: EntityType

    similarity_score: float = Field(
        ge=0.0,
        le=100.0
    )

    match_type: Literal[
        "exact",
        "normalized",
        "alias",
        "fuzzy",
        "new"
    ]

    decision: Literal[
        "merge",
        "review",
        "keep_separate"
    ]

    reason: str


class EntityResolutionResponse(BaseModel):

    resolved_entities: list[ResolvedEntity] = Field(
        default_factory=list
    )

    matches: list[EntityMatch] = Field(
        default_factory=list
    )

    original_entity_count: int = Field(
        default=0,
        ge=0
    )

    resolved_entity_count: int = Field(
        default=0,
        ge=0
    )

    merged_entity_count: int = Field(
        default=0,
        ge=0
    )

    warnings: list[str] = Field(
        default_factory=list
    )