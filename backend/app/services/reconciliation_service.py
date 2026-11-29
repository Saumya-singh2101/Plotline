import logging

from app.schemas.relationships import (
    ExtractedRelationship,
    EntityReference
)

from app.schemas.entity_resolution import (
    EntityResolutionResponse
)

from app.utils.name_normalizer import NameNormalizer


logger = logging.getLogger(__name__)


class ReconciliationService:

    SYMMETRIC_RELATIONSHIPS = {
        "SIBLING_OF",
        "FRIEND_OF",
        "ALLIED_WITH"
    }

    @staticmethod
    def build_entity_mapping(
        resolution: EntityResolutionResponse
    ) -> dict:

        mapping = {}

        for entity in resolution.resolved_entities:

            canonical_reference = EntityReference(
                name=entity.canonical_name,
                entity_type=entity.entity_type
            )

            names = [
                entity.canonical_name,
                *entity.original_names
            ]

            for name in names:

                key = (
                    NameNormalizer.normalize(name),
                    entity.entity_type
                )

                mapping[key] = canonical_reference

        return mapping

    @classmethod
    def reconcile_relationships(
        cls,
        relationships: list[ExtractedRelationship],
        resolution: EntityResolutionResponse
    ) -> tuple[list[ExtractedRelationship], list[str]]:

        mapping = cls.build_entity_mapping(resolution)

        reconciled_relationships = []
        warnings = []
        seen_relationships = set()

        for relationship in relationships:

            source_key = (
                NameNormalizer.normalize(
                    relationship.source.name
                ),
                relationship.source.entity_type
            )

            target_key = (
                NameNormalizer.normalize(
                    relationship.target.name
                ),
                relationship.target.entity_type
            )

            source = mapping.get(source_key)
            target = mapping.get(target_key)

            if source is None or target is None:

                warnings.append(
                    f"Unresolved relationship: "
                    f"{relationship.source.name} "
                    f"-> {relationship.target.name}"
                )

                continue

            if source == target:

                warnings.append(
                    f"Removed self-referencing relationship: "
                    f"{source.name}"
                )

                continue

            updated_relationship = relationship.model_copy(
                deep=True,
                update={
                    "source": source.model_copy(deep=True),
                    "target": target.model_copy(deep=True)
                }
            )

            endpoints = (
                (
                    NameNormalizer.normalize(source.name),
                    source.entity_type
                ),
                (
                    NameNormalizer.normalize(target.name),
                    target.entity_type
                )
            )

            if (
                relationship.relationship_type.value
                in cls.SYMMETRIC_RELATIONSHIPS
            ):
                endpoints = tuple(sorted(endpoints))

            relationship_key = (
                endpoints,
                relationship.relationship_type,
                relationship.temporal_status,
                relationship.evidence.supporting_text,
                relationship.evidence.source_type
            )

            if relationship_key in seen_relationships:
                continue

            seen_relationships.add(relationship_key)

            reconciled_relationships.append(
                updated_relationship
            )

        logger.info(
            "Relationship reconciliation completed: "
            "%d original relationships, "
            "%d reconciled relationships",
            len(relationships),
            len(reconciled_relationships)
        )

        return reconciled_relationships, warnings