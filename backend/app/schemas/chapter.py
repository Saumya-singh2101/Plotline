from uuid import UUID
from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict


class ChapterCreate(BaseModel):
    chapter_number: int = Field(ge=1, le=2147483647)
    title: str = Field(min_length=1, max_length=255)
    content: str = ""


class ChapterUpdate(BaseModel):
    chapter_number: int | None = Field(
        default=None, ge=1, le=2147483647
    )
    title: str | None = Field(
        default=None, min_length=1, max_length=255
    )
    content: str | None = None


class ChapterResponse(BaseModel):
    chapter_id: UUID
    story_id: UUID
    chapter_number: int
    title: str
    content: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class RevisionResponse(BaseModel):
    revision_id: UUID
    chapter_id: UUID
    content: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)