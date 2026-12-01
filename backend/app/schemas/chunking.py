from pydantic import BaseModel, Field, model_validator


class NarrativeChunk(BaseModel):

    chunk_index: int = Field(ge=0)

    text: str = Field(min_length=1)

    token_count: int = Field(gt=0)

    start_offset: int = Field(ge=0)

    end_offset: int = Field(gt=0)

    @model_validator(mode="after")
    def validate_offsets(self):

        if self.end_offset <= self.start_offset:
            raise ValueError("Invalid chunk offsets")

        if self.end_offset - self.start_offset != len(self.text):
            raise ValueError("Chunk text and offsets do not match")

        return self


class ChunkingResult(BaseModel):

    total_chunks: int

    original_character_count: int

    original_token_count: int

    max_chunk_tokens: int

    overlap_tokens: int

    chunks: list[NarrativeChunk]
