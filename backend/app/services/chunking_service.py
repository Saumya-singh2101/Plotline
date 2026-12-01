import re

from app.schemas.chunking import (
    NarrativeChunk,
    ChunkingResult
)

from app.services.embedding_service import EmbeddingService


class ChunkingService:

    DEFAULT_MAX_TOKENS = 220

    DEFAULT_OVERLAP_TOKENS = 40

    SENTENCE_BOUNDARY = re.compile(
        r'(?<=[.!?])\s+|\n\s*\n'
    )

    @staticmethod
    def _trim_span(
        text: str,
        start: int,
        end: int
    ) -> tuple[int, int]:

        while start < end and text[start].isspace():
            start += 1

        while end > start and text[end - 1].isspace():
            end -= 1

        return start, end

    @classmethod
    def _sentence_spans(
        cls,
        text: str
    ) -> list[tuple[int, int]]:

        spans = []

        start = 0

        for match in cls.SENTENCE_BOUNDARY.finditer(text):

            left, right = cls._trim_span(
                text,
                start,
                match.start()
            )

            if left < right:
                spans.append((left, right))

            start = match.end()

        left, right = cls._trim_span(
            text,
            start,
            len(text)
        )

        if left < right:
            spans.append((left, right))

        return spans

    @classmethod
    def _split_long_span(
        cls,
        text: str,
        start: int,
        end: int,
        max_tokens: int
    ) -> list[tuple[int, int]]:

        spans = []

        cursor = start

        while cursor < end:

            while cursor < end and text[cursor].isspace():
                cursor += 1

            if cursor >= end:
                break

            remaining = text[cursor:end]

            if EmbeddingService.count_tokens(
                remaining
            ) <= max_tokens:

                spans.append((cursor, end))
                break

            low = cursor + 1
            high = end
            best = cursor

            while low <= high:

                middle = (low + high) // 2

                candidate = text[cursor:middle]

                token_count = EmbeddingService.count_tokens(
                    candidate
                )

                if token_count <= max_tokens:
                    best = middle
                    low = middle + 1
                else:
                    high = middle - 1

            if best <= cursor:
                raise RuntimeError(
                    "Unable to split oversized narrative span"
                )

            boundary = best

            for match in re.finditer(
                r'\s+',
                text[cursor:best]
            ):
                if match.start() > 0:
                    boundary = cursor + match.start()

            left, right = cls._trim_span(
                text,
                cursor,
                boundary
            )

            if left < right:
                spans.append((left, right))

            cursor = boundary

        return spans

    @classmethod
    def chunk_text(
        cls,
        text: str,
        max_tokens: int = DEFAULT_MAX_TOKENS,
        overlap_tokens: int = DEFAULT_OVERLAP_TOKENS
    ) -> ChunkingResult:

        if not isinstance(text, str):
            raise TypeError("Narrative content must be text")

        if not text.strip():
            raise ValueError("Narrative content cannot be empty")

        model_limit = EmbeddingService.get_max_tokens()

        if not 8 <= max_tokens <= model_limit:
            raise ValueError("Invalid maximum chunk size")

        if not 0 <= overlap_tokens < max_tokens:
            raise ValueError("Invalid chunk overlap")

        sentence_spans = cls._sentence_spans(text)

        units = []

        for start, end in sentence_spans:

            token_count = EmbeddingService.count_tokens(
                text[start:end]
            )

            if token_count <= max_tokens:
                units.append((start, end))

            else:
                units.extend(
                    cls._split_long_span(
                        text,
                        start,
                        end,
                        max_tokens
                    )
                )

        chunks = []

        current = []

        def save_chunk(spans):

            if not spans:
                return

            start = spans[0][0]

            end = spans[-1][1]

            content = text[start:end]

            token_count = EmbeddingService.count_tokens(
                content
            )

            if token_count > max_tokens:
                raise RuntimeError(
                    "Generated chunk exceeds token limit"
                )

            chunks.append(
                NarrativeChunk(
                    chunk_index=len(chunks),
                    text=content,
                    token_count=token_count,
                    start_offset=start,
                    end_offset=end
                )
            )

        for unit in units:

            if not current:
                current = [unit]
                continue

            candidate = text[
                current[0][0]:unit[1]
            ]

            if EmbeddingService.count_tokens(
                candidate
            ) <= max_tokens:

                current.append(unit)
                continue

            save_chunk(current)

            overlap = []

            if overlap_tokens > 0:

                for previous in reversed(current):

                    proposed = [previous] + overlap

                    overlap_text = text[
                        proposed[0][0]:proposed[-1][1]
                    ]

                    if EmbeddingService.count_tokens(
                        overlap_text
                    ) > overlap_tokens:

                        break

                    combined = text[
                        proposed[0][0]:unit[1]
                    ]

                    if EmbeddingService.count_tokens(
                        combined
                    ) > max_tokens:

                        break

                    overlap = proposed

            current = overlap + [unit]

        save_chunk(current)

        return ChunkingResult(
            total_chunks=len(chunks),
            original_character_count=len(text),
            original_token_count=(
                EmbeddingService.count_tokens(text)
            ),
            max_chunk_tokens=max_tokens,
            overlap_tokens=overlap_tokens,
            chunks=chunks
        )
