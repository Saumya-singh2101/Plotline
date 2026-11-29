import logging
import time

from app.workflows.state import AnalysisState

from app.services.entity_resolution_service import (
    EntityResolutionService
)

from app.services.reconciliation_service import (
    ReconciliationService
)

from app.services.extraction_service import (
    CharacterExtractionService
)

from app.services.relationship_service import (
    RelationshipExtractionService
)


logger = logging.getLogger(__name__)


# Node 1: Character Extraction

def character_extraction_node(
    state: AnalysisState
) -> dict:

    logger.info("Character extraction node started")

    start_time = time.perf_counter()

    result = CharacterExtractionService.extract_characters(
        state["chapter_content"]
    )

    elapsed_time = time.perf_counter() - start_time

    logger.info(
        "Character extraction node completed: "
        "%d characters in %.2f seconds",
        len(result.characters),
        elapsed_time
    )

    return {
        "character_result": result,

        "character_extraction_seconds": round(
            elapsed_time, 3
        )
    }


# Node 2: Relationship Extraction

def relationship_extraction_node(
    state: AnalysisState
) -> dict:

    logger.info("Relationship extraction node started")

    start_time = time.perf_counter()

    result = (
        RelationshipExtractionService.extract_relationships(
            state["chapter_content"]
        )
    )

    elapsed_time = time.perf_counter() - start_time

    logger.info(
        "Relationship extraction node completed: "
        "%d entities and %d relationships in %.2f seconds",
        len(result.entities),
        len(result.relationships),
        elapsed_time
    )

    return {
        "relationship_result": result,

        "relationship_extraction_seconds": round(
            elapsed_time, 3
        )
    }


# Node 3: Entity Resolution and Reconciliation

def entity_resolution_node(
    state: AnalysisState
) -> dict:

    logger.info("Entity resolution node started")

    start_time = time.perf_counter()

    relationship_result = state["relationship_result"]

    resolution = EntityResolutionService.resolve_entities(
        relationship_result.entities
    )

    reconciled, warnings = (
        ReconciliationService.reconcile_relationships(
            relationship_result.relationships,
            resolution
        )
    )

    elapsed_time = time.perf_counter() - start_time

    logger.info(
        "Entity resolution completed: "
        "%d original entities, "
        "%d resolved entities, "
        "%d reconciled relationships",
        resolution.original_entity_count,
        resolution.resolved_entity_count,
        len(reconciled)
    )

    return {
        "resolution_result": resolution,

        "reconciled_relationships": reconciled,

        "reconciliation_warnings": warnings,

        "entity_resolution_seconds": round(
            elapsed_time, 3
        )
    }


# Node 4: Final Aggregation

def aggregation_node(
    state: AnalysisState
) -> dict:

    logger.info("Aggregation node started")

    character_result = state["character_result"]

    relationship_result = state["relationship_result"]

    resolution = state["resolution_result"]

    reconciled = state["reconciled_relationships"]

    # Combine warnings from all processing stages

    warnings = [
        f"Character extraction: {warning}"
        for warning in character_result.warnings
    ]

    warnings.extend(
        f"Relationship extraction: {warning}"
        for warning in relationship_result.warnings
    )

    warnings.extend(
        f"Entity resolution: {warning}"
        for warning in resolution.warnings
    )

    warnings.extend(
        f"Reconciliation: {warning}"
        for warning in state["reconciliation_warnings"]
    )

    # Calculate final counts

    character_count = len(
        character_result.characters
    )

    entity_count = (
        resolution.resolved_entity_count
    )

    relationship_count = len(reconciled)

    logger.info(
        "Aggregation completed: "
        "%d characters, %d resolved entities, "
        "%d reconciled relationships",
        character_count,
        entity_count,
        relationship_count
    )

    return {
        "character_count": character_count,

        "entity_count": entity_count,

        "relationship_count": relationship_count,

        "warnings": warnings,

        "status": "completed"
    }