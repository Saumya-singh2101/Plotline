from uuid import UUID

from pydantic import BaseModel

from app.schemas.extraction import ExtractedCharacter

from app.schemas.relationships import (
    ExtractedEntity,
    ExtractedRelationship
)

from app.schemas.entity_resolution import (
    EntityResolutionResponse
)


class ChapterAnalysisResponse(BaseModel):
    semantic_memory: dict | None = None


    # Chapter metadata

    story_id: UUID
    chapter_id: UUID
    chapter_number: int
    revision_id: UUID

    # Intelligence metrics

    character_count: int
    entity_count: int
    relationship_count: int

    # Extracted intelligence

    characters: list[ExtractedCharacter]
    entities: list[ExtractedEntity]
    relationships: list[ExtractedRelationship]

    # Entity resolution results

    entity_resolution: EntityResolutionResponse

    # Performance metrics

    character_extraction_seconds: float
    relationship_extraction_seconds: float
    entity_resolution_seconds: float
    processing_time_seconds: float

    # AI metadata

    model_used: str

    warnings: list[str]
