from uuid import UUID

from pydantic import BaseModel

from app.schemas.extraction import ExtractedCharacter

from app.schemas.relationships import (
    ExtractedEntity,
    ExtractedRelationship
)


class ChapterAnalysisResponse(BaseModel):

    story_id: UUID
    chapter_id: UUID
    chapter_number: int
    revision_id: UUID

    character_count: int
    entity_count: int
    relationship_count: int

    characters: list[ExtractedCharacter]
    entities: list[ExtractedEntity]
    relationships: list[ExtractedRelationship]

    character_extraction_seconds: float
    relationship_extraction_seconds: float
    processing_time_seconds: float

    model_used: str

    warnings: list[str]