import logging

from app.schemas.relationships import (
    ExtractedEntity,
    EntityType
)

from app.schemas.entity_resolution import (
    ResolvedEntity,
    EntityMatch,
    EntityResolutionResponse
)

from app.utils.name_normalizer import NameNormalizer
from app.utils.name_similarity import NameSimilarity


logger = logging.getLogger(__name__)


class EntityResolutionService:

    @classmethod
    def resolve_entities(
        cls,
        entities: list[ExtractedEntity],
        similarity_threshold: float = 85.0
    ) -> EntityResolutionResponse:

        if not 0 <= similarity_threshold <= 100:
            raise ValueError(
                "Similarity threshold must be between 0 and 100"
            )

        resolved_entities = []
        matches = []
        warnings = []

        merged_count = 0

        for entity in entities:

            normalized_name = NameNormalizer.normalize(
                entity.name
            )

            if not normalized_name:
                warnings.append(
                    f"Invalid entity name: {entity.name!r}"
                )
                continue

            exact_matches = [
                candidate
                for candidate in resolved_entities
                if (
                    candidate.entity_type == entity.entity_type
                    and candidate.normalized_name == normalized_name
                )
            ]

            if exact_matches:

                candidate = exact_matches[0]

                cls.merge_entity(candidate, entity)

                matches.append(
                    EntityMatch(
                        original_name=entity.name,
                        canonical_name=candidate.canonical_name,
                        entity_type=entity.entity_type,
                        similarity_score=100.0,
                        match_type="normalized",
                        decision="merge",
                        reason="Identical normalized name and entity type"
                    )
                )

                merged_count += 1
                continue

            best_candidate = None
            best_score = 0.0
            best_match_type = "fuzzy"

            for candidate in resolved_entities:

                if candidate.entity_type != entity.entity_type:
                    continue

                candidate_aliases = {
                    NameNormalizer.normalize(alias)
                    for alias in candidate.aliases
                    if alias.strip()
                }

                if normalized_name in candidate_aliases:

                    score = 100.0
                    match_type = "alias"

                else:

                    score = NameSimilarity.calculate_similarity(
                        entity.name,
                        candidate.canonical_name,
                        ignore_titles=(
                            entity.entity_type == EntityType.CHARACTER
                        )
                    )

                    match_type = "fuzzy"

                if score > best_score:

                    best_score = score
                    best_candidate = candidate
                    best_match_type = match_type

            if (
                best_candidate is not None
                and best_score >= similarity_threshold
            ):

                matches.append(
                    EntityMatch(
                        original_name=entity.name,
                        canonical_name=best_candidate.canonical_name,
                        entity_type=entity.entity_type,
                        similarity_score=best_score,
                        match_type=best_match_type,
                        decision="review",
                        reason="Potential identity match requires confirmation"
                    )
                )

                warnings.append(
                    f"Potential duplicate: {entity.name} "
                    f"and {best_candidate.canonical_name} "
                    f"(score: {best_score})"
                )

            else:

                matches.append(
                    EntityMatch(
                        original_name=entity.name,
                        canonical_name=entity.name,
                        entity_type=entity.entity_type,
                        similarity_score=best_score,
                        match_type="new",
                        decision="keep_separate",
                        reason="No sufficiently similar entity found"
                    )
                )

            # Preserve unconfirmed entities separately

            resolved_entities.append(
                ResolvedEntity(
                    canonical_name=entity.name,
                    normalized_name=normalized_name,
                    entity_type=entity.entity_type,
                    aliases=entity.aliases.copy(),
                    original_names=[entity.name],
                    description=entity.description
                )
            )

        logger.info(
            "Entity resolution completed: "
            "%d original entities, "
            "%d resolved entities, "
            "%d merged entities",
            len(entities),
            len(resolved_entities),
            merged_count
        )

        return EntityResolutionResponse(
            resolved_entities=resolved_entities,
            matches=matches,
            original_entity_count=len(entities),
            resolved_entity_count=len(resolved_entities),
            merged_entity_count=merged_count,
            warnings=warnings
        )

    @staticmethod
    def merge_entity(
        existing: ResolvedEntity,
        incoming: ExtractedEntity
    ) -> None:

        existing.original_names = list(
            dict.fromkeys(
                existing.original_names + [incoming.name]
            )
        )

        existing.aliases = list(
            dict.fromkeys(
                existing.aliases + incoming.aliases
            )
        )

        if (
            not existing.description
            and incoming.description
        ):
            existing.description = incoming.description