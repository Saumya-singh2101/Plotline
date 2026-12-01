from uuid import UUID

from pydantic import BaseModel, Field


class VectorIndexRequest(BaseModel):

    user_id: UUID

    story_id: UUID

    chapter_id: UUID

    revision_id: UUID

    chapter_number: int = Field(gt=0)

    content: str = Field(min_length=1)


class VectorIndexResult(BaseModel):

    story_id: UUID

    chapter_id: UUID

    revision_id: UUID

    chunk_count: int = Field(ge=0)

    indexed_count: int = Field(ge=0)

    embedding_dimension: int

    embedding_model: str

    content_hash: str

    processing_time_seconds: float = Field(ge=0)

    status: str
