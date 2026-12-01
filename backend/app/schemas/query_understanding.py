from uuid import UUID

from pydantic import BaseModel, Field


class EntityCandidate(BaseModel):

    entity_id: str

    name: str = Field(min_length=1)

    entity_type: str

    normalized_name: str

    aliases: list[str] = Field(
        default_factory=list
    )

    revision_id: UUID
