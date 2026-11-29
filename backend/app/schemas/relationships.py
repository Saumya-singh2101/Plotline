from typing import Literal
from enum import Enum

from pydantic import BaseModel, Field

from app.schemas.extraction import Evidence


class EntityType(str, Enum):
    CHARACTER = "Character"
    LOCATION = "Location"
    ORGANIZATION = "Organization"
    OBJECT = "Object"
    FACTION = "Faction"


class RelationshipType(str, Enum):
    FRIEND_OF = "FRIEND_OF"
    ENEMY_OF = "ENEMY_OF"
    SIBLING_OF = "SIBLING_OF"
    PARENT_OF = "PARENT_OF"
    CHILD_OF = "CHILD_OF"
    LOVES = "LOVES"
    BETRAYED = "BETRAYED"
    BELONGS_TO = "BELONGS_TO"
    LIVES_IN = "LIVES_IN"
    LOCATED_IN = "LOCATED_IN"
    TRAVELLED_TO = "TRAVELLED_TO"
    POSSESSES = "POSSESSES"
    LEADS = "LEADS"
    SERVES = "SERVES"
    PROTECTS = "PROTECTS"
    ALLIED_WITH = "ALLIED_WITH"
    KNOWS_ABOUT = "KNOWS_ABOUT"
    MENTOR_OF = "MENTOR_OF"


class ExtractedEntity(BaseModel):
    name: str = Field(min_length=1)

    entity_type: EntityType

    aliases: list[str] = Field(default_factory=list)

    description: str | None = None

    evidence: list[Evidence] = Field(min_length=1)


class EntityReference(BaseModel):
    name: str = Field(min_length=1)

    entity_type: EntityType


class ExtractedRelationship(BaseModel):
    source: EntityReference

    target: EntityReference

    relationship_type: RelationshipType

    description: str | None = None

    temporal_status: Literal[
        "current",
        "historical",
        "unknown"
    ] = "unknown"

    evidence: Evidence


class RelationshipExtractionResponse(BaseModel):
    entities: list[ExtractedEntity] = Field(
        default_factory=list
    )

    relationships: list[ExtractedRelationship] = Field(
        default_factory=list
    )

    warnings: list[str] = Field(
        default_factory=list
    )