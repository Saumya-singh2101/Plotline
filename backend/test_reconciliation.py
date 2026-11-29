from app.schemas.extraction import Evidence

from app.schemas.relationships import (
    ExtractedEntity,
    ExtractedRelationship,
    EntityReference
)

from app.services.entity_resolution_service import (
    EntityResolutionService
)

from app.services.reconciliation_service import (
    ReconciliationService
)


evidence = Evidence(
    supporting_text="King Alexander was Aurora's father.",
    source_type="explicit",
    confidence=1.0
)


entities = [
    ExtractedEntity(
        name=name,
        entity_type="Character",
        evidence=[evidence]
    )
    for name in [
        "King Alexander",
        "KING ALEXANDER",
        "Aurora"
    ]
]


relationships = [
    ExtractedRelationship(
        source=EntityReference(
            name=name,
            entity_type="Character"
        ),
        target=EntityReference(
            name="Aurora",
            entity_type="Character"
        ),
        relationship_type="PARENT_OF",
        evidence=evidence
    )
    for name in [
        "King Alexander",
        "KING ALEXANDER"
    ]
]


resolution = EntityResolutionService.resolve_entities(
    entities
)


reconciled, warnings = (
    ReconciliationService.reconcile_relationships(
        relationships,
        resolution
    )
)


print("Original entities:", len(entities))

print(
    "Resolved entities:",
    resolution.resolved_entity_count
)

print("Original relationships:", len(relationships))

print("Reconciled relationships:", len(reconciled))

print("\nFinal relationships:")

for relationship in reconciled:

    print(
        relationship.source.name,
        "->",
        relationship.relationship_type.value,
        "->",
        relationship.target.name
    )

print("\nWarnings:", warnings)


assert resolution.resolved_entity_count == 2

assert len(reconciled) == 1

assert reconciled[0].source.name == "King Alexander"

assert reconciled[0].target.name == "Aurora"

assert not warnings

print("\nAll reconciliation tests passed.")