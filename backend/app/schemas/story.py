from uuid import UUID
from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict


class StoryCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    genre: str | None = Field(default=None, max_length=100)
    description: str | None = None


class StoryUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    genre: str | None = Field(default=None, max_length=100)
    description: str | None = None


class StoryResponse(BaseModel):
    story_id: UUID
    user_id: UUID
    title: str
    genre: str | None
    description: str | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)