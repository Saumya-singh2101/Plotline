from uuid import UUID

from pydantic import BaseModel, Field


class RetrievalRequest(BaseModel):

    user_id: UUID

    story_id: UUID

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

    allowed_revision_ids: list[UUID] | None = None

    min_similarity: float | None = Field(
        default=None,
        ge=-1.0,
        le=1.0
    )


class RetrievedChunk(BaseModel):

    vector_id: str

    story_id: UUID

    chapter_id: UUID

    revision_id: UUID

    chapter_number: int

    chunk_index: int

    text: str

    token_count: int

    start_offset: int

    end_offset: int

    distance: float = Field(
        ge=0.0,
        le=2.0
    )

    similarity: float = Field(
        ge=-1.0,
        le=1.0
    )

    rank: int = Field(gt=0)


class RetrievalResponse(BaseModel):

    story_id: UUID

    query: str

    requested_top_k: int

    total_results: int

    embedding_model: str

    embedding_time_seconds: float

    search_time_seconds: float

    processing_time_seconds: float

    results: list[RetrievedChunk]

