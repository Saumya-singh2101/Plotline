from app.services.chunking_service import ChunkingService


text = (
    "Princess Elara was the 24-year-old daughter of "
    "King Aldric, the ruler of Eldoria. "
    "She had silver hair, violet eyes and pale skin. "
    "She was courageous and compassionate. "
    "Elara secretly loved Rowan, a royal knight "
    "with black hair and green eyes. "
    "Her elder brother Prince Lucian was ambitious "
    "and ruthless. "
    "Lucian betrayed Eldoria and joined the Shadow Brotherhood. "
    "Lord Varek led the Shadow Brotherhood. "
    "King Aldric ordered Rowan to investigate the betrayal. "
    "Meanwhile, Lucian travelled to the kingdom of Drakmoor."
)


def validate_result(source, result):

    assert result.total_chunks == len(result.chunks)

    covered = set()

    for index, chunk in enumerate(result.chunks):

        assert chunk.chunk_index == index

        assert chunk.token_count <= result.max_chunk_tokens

        assert chunk.text == source[
            chunk.start_offset:chunk.end_offset
        ]

        covered.update(
            range(chunk.start_offset, chunk.end_offset)
        )

    assert all(
        character.isspace() or index in covered
        for index, character in enumerate(source)
    )


result = ChunkingService.chunk_text(
    text,
    max_tokens=50,
    overlap_tokens=20
)

print("\n===== PLOTLINE CHUNKING TEST =====")

print("Original tokens:", result.original_token_count)
print("Total chunks:", result.total_chunks)

for chunk in result.chunks:

    print(f"\nCHUNK {chunk.chunk_index + 1}")
    print("Tokens:", chunk.token_count)

    print(
        "Offsets:",
        chunk.start_offset,
        chunk.end_offset
    )

    print("Text:", chunk.text)


validate_result(text, result)

assert result.total_chunks > 1

print("\nToken limit validation: PASSED")
print("Source provenance validation: PASSED")
print("Content coverage validation: PASSED")


overlap_exists = any(
    current.start_offset < previous.end_offset
    for previous, current in zip(
        result.chunks,
        result.chunks[1:]
    )
)

assert overlap_exists

print("Overlap validation: PASSED")


long_text = (
    "The ancient kingdom stood beyond the mountains "
    * 100
)

long_result = ChunkingService.chunk_text(long_text)

validate_result(long_text, long_result)

assert long_result.total_chunks > 1

print("Oversized sentence splitting: PASSED")


try:
    ChunkingService.chunk_text("   ")
except ValueError:
    print("Empty input validation: PASSED")
else:
    raise AssertionError("Empty content was accepted")


assert (
    ChunkingService.chunk_text(
        text,
        max_tokens=50,
        overlap_tokens=20
    ) == result
)

print("Deterministic chunking: PASSED")

print("\nALL CHUNKING TESTS PASSED")
