from typing import Literal

from pydantic import BaseModel, Field


class Evidence(BaseModel):
    supporting_text: str = Field(min_length=1)

    source_type: Literal["explicit", "inferred"]

    confidence: float = Field(ge=0.0, le=1.0)


class CharacterFact(BaseModel):
    attribute: str
    value: str
    evidence: Evidence


class CharacterAppearance(BaseModel):
    hair_color: str | None = None
    eye_color: str | None = None
    skin_tone: str | None = None
    height: str | None = None
    build: str | None = None
    clothing: str | None = None

    distinguishing_features: list[str] = Field(
        default_factory=list
    )


class ExtractedCharacter(BaseModel):
    name: str = Field(min_length=1)

    aliases: list[str] = Field(default_factory=list)

    age: int | None = Field(default=None, ge=0)
    gender: str | None = None
    role: str | None = None
    occupation: str | None = None

    appearance: CharacterAppearance = Field(
        default_factory=CharacterAppearance
    )

    personality: list[str] = Field(default_factory=list)
    motivations: list[str] = Field(default_factory=list)
    abilities: list[str] = Field(default_factory=list)

    status: Literal[
        "alive",
        "dead",
        "missing",
        "unknown"
    ] = "unknown"

    location: str | None = None

    facts: list[CharacterFact] = Field(
        default_factory=list
    )

    evidence: list[Evidence] = Field(
        min_length=1
    )


class CharacterExtractionResponse(BaseModel):
    characters: list[ExtractedCharacter] = Field(
        default_factory=list
    )

    warnings: list[str] = Field(
        default_factory=list
    )
    