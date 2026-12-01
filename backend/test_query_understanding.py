from uuid import uuid4

from app.schemas.query_understanding import (
    EntityCandidate
)

from app.services.query_understanding_service import (
    QueryUnderstandingService
)


revision_id = uuid4()


candidates = [
    EntityCandidate(
        entity_id="test-elara",
        name="Elara",
        normalized_name="elara",
        entity_type="Character",
        aliases=[
            "Princess Elara",
            "Silver Princess"
        ],
        revision_id=revision_id
    ),

    EntityCandidate(
        entity_id="test-lucian",
        name="Lucian",
        normalized_name="lucian",
        entity_type="Character",
        aliases=["Prince Lucian"],
        revision_id=revision_id
    ),

    EntityCandidate(
        entity_id="test-eldoria",
        name="Eldoria",
        normalized_name="eldoria",
        entity_type="Location",
        revision_id=revision_id
    ),

    EntityCandidate(
        entity_id="test-brotherhood",
        name="Shadow Brotherhood",
        normalized_name="shadow brotherhood",
        entity_type="Organization",
        revision_id=revision_id
    )
]


def understand(query, **kwargs):

    return QueryUnderstandingService.understand(
        query,
        candidates,
        **kwargs
    )


print("\n===== QUERY UNDERSTANDING TEST =====")


result = understand(
    "What is the relationship between Elara and Lucian?"
)

assert {
    item.name
    for item in result.matched_entities
} == {"Elara", "Lucian"}

assert all(
    item.match_method == "exact"
    for item in result.matched_entities
)

print("Exact entity matching: PASSED")


result = understand(
    "Who is the Silver Princess?"
)

assert result.matched_entities[0].name == "Elara"

assert (
    result.matched_entities[0].match_method
    == "alias"
)

print("Alias matching: PASSED")


result = understand(
    "What happened to Elaraa?"
)

assert result.matched_entities[0].name == "Elara"

assert (
    result.matched_entities[0].match_method
    == "fuzzy"
)

print("Fuzzy matching: PASSED")


result = understand(
    "WHO RULED ELDORIA?"
)

assert result.matched_entities[0].name == "Eldoria"

print("Case normalization: PASSED")


result = understand(
    "Who led the Shadow Brotherhood?"
)

assert (
    result.matched_entities[0].name
    == "Shadow Brotherhood"
)

print("Multi-word entity matching: PASSED")


result = understand(
    "What happened yesterday?"
)

assert not result.matched_entities

assert result.warnings

print("No-match handling: PASSED")


assert not QueryUnderstandingService.contains_phrase(
    "elaramoon",
    "elara"
)

print("Word boundary validation: PASSED")


result = understand(
    "Elara and Lucian visited Eldoria",
    max_matches=1
)

assert len(result.matched_entities) == 1

print("Match limit validation: PASSED")


result = QueryUnderstandingService.understand(
    "Elara",
    candidates + candidates
)

assert len(result.matched_entities) == 1

print("Duplicate candidate handling: PASSED")


try:

    understand("   ")

except ValueError:

    print("Empty query rejection: PASSED")

else:

    raise AssertionError("Empty query accepted")


assert understand(
    "Elara and Lucian"
) == understand(
    "Elara and Lucian"
)

print("Deterministic ranking: PASSED")


print("\nALL QUERY UNDERSTANDING TESTS PASSED")
