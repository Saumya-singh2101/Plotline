import logging
import time

from app.services.groq_service import GroqService

from app.schemas.relationships import (
    RelationshipExtractionResponse
)

from app.prompts.relationships import (
    RELATIONSHIP_EXTRACTION_SYSTEM_PROMPT,
    build_relationship_extraction_prompt
)


logger = logging.getLogger(__name__)


class RelationshipExtractionService:

    @staticmethod
    def extract_relationships(
        chapter_content: str
    ) -> RelationshipExtractionResponse:

        if not chapter_content.strip():
            return RelationshipExtractionResponse(
                entities=[],
                relationships=[],
                warnings=["Chapter content is empty"]
            )

        start_time = time.perf_counter()

        result = GroqService.generate_structured(
            prompt=build_relationship_extraction_prompt(
                chapter_content
            ),
            response_schema=RelationshipExtractionResponse,
            system_prompt=(
                RELATIONSHIP_EXTRACTION_SYSTEM_PROMPT
            ),
            temperature=0.1,
            max_tokens=8192
        )

        result = RelationshipExtractionService.validate_result(
            result,
            chapter_content
        )

        elapsed_time = time.perf_counter() - start_time

        logger.info(
            "Extracted %d entities and %d relationships "
            "in %.2f seconds",
            len(result.entities),
            len(result.relationships),
            elapsed_time
        )

        return result

    @staticmethod
    def validate_result(
        result: RelationshipExtractionResponse,
        chapter_content: str
    ) -> RelationshipExtractionResponse:

        valid_entities = []
        valid_relationships = []

        entity_keys = set()

        for entity in result.entities:

            valid_evidence = [
                evidence
                for evidence in entity.evidence
                if evidence.supporting_text in chapter_content
            ]

            if not valid_evidence:

                result.warnings.append(
                    f"Rejected entity {entity.name}: "
                    "Invalid evidence"
                )

                continue

            entity_key = (
                entity.name.strip().casefold(),
                entity.entity_type
            )

            if entity_key in entity_keys:
                continue

            entity_keys.add(entity_key)

            entity.evidence = valid_evidence

            valid_entities.append(entity)

        relationship_keys = set()

        symmetric_types = {
            "SIBLING_OF",
            "FRIEND_OF",
            "ALLIED_WITH"
        }

        for relationship in result.relationships:

            source_key = (
                relationship.source.name.strip().casefold(),
                relationship.source.entity_type
            )

            target_key = (
                relationship.target.name.strip().casefold(),
                relationship.target.entity_type
            )

            if (
                source_key not in entity_keys
                or target_key not in entity_keys
            ):

                result.warnings.append(
                    "Rejected relationship: Missing entity"
                )

                continue

            if source_key == target_key:

                result.warnings.append(
                    "Rejected self-referencing relationship"
                )

                continue

            if (
                relationship.evidence.supporting_text
                not in chapter_content
            ):

                result.warnings.append(
                    f"Rejected relationship: "
                    f"{relationship.source.name} "
                    f"-[{relationship.relationship_type.value}]-> "
                    f"{relationship.target.name}: "
                    f"Invalid evidence: "
                    f"{relationship.evidence.supporting_text!r}"
                )

                continue

            endpoints = (source_key, target_key)

            if (
                relationship.relationship_type.value
                in symmetric_types
            ):
                endpoints = tuple(sorted(endpoints))

            relationship_key = (
                endpoints,
                relationship.relationship_type,
                relationship.temporal_status,
                relationship.evidence.supporting_text
            )

            if relationship_key in relationship_keys:
                continue

            relationship_keys.add(relationship_key)

            valid_relationships.append(relationship)

        result.entities = valid_entities
        result.relationships = valid_relationships

        return result