from uuid import UUID

from pydantic import BaseModel, Field


class SemanticSearchRequest(BaseModel):

    query: str = Field(
        min_length=1,
        max_length=2000
    )

    top_k: int = Field(
        default=5,
        ge=1,
        le=50
    )

    chapter_id: UUID | None = None

    revision_id: UUID | None = None

    min_similarity: float | None = Field(
        default=None,
        ge=-1.0,
        le=1.0
    )
