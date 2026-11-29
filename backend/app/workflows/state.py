from typing import TypedDict, NotRequired

from app.schemas.extraction import (
    CharacterExtractionResponse
)

from app.schemas.relationships import (
    RelationshipExtractionResponse,
    ExtractedRelationship
)

from app.schemas.entity_resolution import (
    EntityResolutionResponse
)


class AnalysisState(TypedDict):

    # Workflow input

    chapter_content: str

    # Character extraction

    character_result: NotRequired[
        CharacterExtractionResponse
    ]

    character_extraction_seconds: NotRequired[float]

    # Relationship extraction

    relationship_result: NotRequired[
        RelationshipExtractionResponse
    ]

    relationship_extraction_seconds: NotRequired[float]

    # Entity resolution

    resolution_result: NotRequired[
        EntityResolutionResponse
    ]

    entity_resolution_seconds: NotRequired[float]

    # Relationship reconciliation

    reconciled_relationships: NotRequired[
        list[ExtractedRelationship]
    ]

    reconciliation_warnings: NotRequired[list[str]]

    # Aggregation

    character_count: NotRequired[int]

    entity_count: NotRequired[int]

    relationship_count: NotRequired[int]

    warnings: NotRequired[list[str]]

    status: NotRequired[str]