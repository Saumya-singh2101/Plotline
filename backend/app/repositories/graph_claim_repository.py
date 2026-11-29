import json
import logging

from uuid import UUID, uuid5, NAMESPACE_URL

from app.config import settings
from app.database.neo4j import get_neo4j_driver
from app.repositories.graph_repository import GraphRepository
from app.schemas.analysis import ChapterAnalysisResponse
from app.utils.name_normalizer import NameNormalizer


logger = logging.getLogger(__name__)


class GraphClaimRepository:

    @staticmethod
    def generate_claim_id(*components: str) -> str:

        identity = json.dumps(
            list(components),
            ensure_ascii=False
        )

        return str(uuid5(NAMESPACE_URL, identity))

    # ==========================================
    # RELATIONSHIP PREPARATION
    # ==========================================

    @classmethod
    def prepare_relationships(
        cls,
        analysis: ChapterAnalysisResponse
    ) -> list[dict]:

        story_id = str(analysis.story_id)
        revision_id = str(analysis.revision_id)

        claims = {}

        for relationship in analysis.relationships:

            source_id = GraphRepository.generate_entity_id(
                story_id,
                revision_id,
                relationship.source.entity_type.value,
                NameNormalizer.normalize(
                    relationship.source.name
                )
            )

            target_id = GraphRepository.generate_entity_id(
                story_id,
                revision_id,
                relationship.target.entity_type.value,
                NameNormalizer.normalize(
                    relationship.target.name
                )
            )

            relationship_type = (
                relationship.relationship_type.value
            )

            evidence = relationship.evidence

            claim_id = cls.generate_claim_id(
                story_id,
                revision_id,
                source_id,
                target_id,
                relationship_type,
                relationship.temporal_status,
                evidence.supporting_text,
                evidence.source_type
            )

            claims[claim_id] = {
                "claim_id": claim_id,
                "source_id": source_id,
                "target_id": target_id,
                "relationship_type": relationship_type,
                "description": relationship.description,
                "temporal_status": (
                    relationship.temporal_status
                ),
                "supporting_text": (
                    evidence.supporting_text
                ),
                "source_type": evidence.source_type,
                "confidence": evidence.confidence
            }

        return list(claims.values())

    # ==========================================
    # RELATIONSHIP PERSISTENCE
    # ==========================================

    @classmethod
    def save_relationships(
        cls,
        analysis: ChapterAnalysisResponse,
        user_id: UUID
    ) -> dict:

        claims = cls.prepare_relationships(analysis)

        driver = get_neo4j_driver()

        with driver.session(
            database=settings.NEO4J_DATABASE
        ) as session:

            saved_count = session.execute_write(
                cls._save_relationships_transaction,
                str(analysis.story_id),
                str(analysis.revision_id),
                str(user_id),
                claims
            )

        logger.info(
            "Saved %d relationship claims",
            saved_count
        )

        return {
            "claims_prepared": len(claims),
            "claims_saved": saved_count
        }

    @staticmethod
    def _save_relationships_transaction(
        tx,
        story_id: str,
        revision_id: str,
        user_id: str,
        claims: list[dict]
    ) -> int:

        result = tx.run(
            """
            MATCH (s:Story {
                story_id: $story_id,
                user_id: $user_id
            })

            MATCH (s)-[:HAS_CHAPTER]->(:Chapter)
                  -[:HAS_REVISION]->(r:Revision {
                      revision_id: $revision_id
                  })

            UNWIND $claims AS item

            MATCH (r)-[:MENTIONS]->(source:Entity {
                entity_id: item.source_id,
                story_id: $story_id
            })

            MATCH (r)-[:MENTIONS]->(target:Entity {
                entity_id: item.target_id,
                story_id: $story_id
            })

            MERGE (claim:RelationshipClaim {
                claim_id: item.claim_id,
                story_id: $story_id
            })

            ON CREATE SET
                claim.created_at = datetime()

            SET
                claim.revision_id = $revision_id,
                claim.relationship_type =
                    item.relationship_type,
                claim.description = item.description,
                claim.temporal_status =
                    item.temporal_status,
                claim.supporting_text =
                    item.supporting_text,
                claim.source_type = item.source_type,
                claim.confidence = item.confidence,
                claim.updated_at = datetime()

            MERGE (source)-[:SOURCE_OF]->(claim)

            MERGE (claim)-[:TARGETS]->(target)

            MERGE (claim)-[:SUPPORTED_BY]->(r)

            RETURN count(claim) AS saved_count
            """,
            story_id=story_id,
            revision_id=revision_id,
            user_id=user_id,
            claims=claims
        )

        record = result.single()

        saved_count = (
            record["saved_count"] if record else 0
        )

        if saved_count != len(claims):

            raise RuntimeError(
                "Relationship persistence mismatch: "
                f"expected {len(claims)}, "
                f"saved {saved_count}"
            )

        return saved_count

    # ==========================================
    # CHARACTER FACT PREPARATION
    # ==========================================

    @classmethod
    def prepare_facts(
        cls,
        analysis: ChapterAnalysisResponse
    ) -> list[dict]:

        story_id = str(analysis.story_id)
        revision_id = str(analysis.revision_id)

        entity_lookup = {}

        for entity in (
            analysis.entity_resolution.resolved_entities
        ):

            if entity.entity_type.value != "Character":
                continue

            entity_id = GraphRepository.generate_entity_id(
                story_id,
                revision_id,
                entity.entity_type.value,
                entity.normalized_name
            )

            for name in [
                entity.canonical_name,
                *entity.original_names
            ]:

                entity_lookup[
                    NameNormalizer.normalize(name)
                ] = entity_id

        facts = {}

        for character in analysis.characters:

            normalized_name = NameNormalizer.normalize(
                character.name
            )

            entity_id = entity_lookup.get(
                normalized_name
            )

            if not entity_id:

                logger.warning(
                    "No resolved entity for character: %s",
                    character.name
                )

                continue

            for fact in character.facts:

                evidence = fact.evidence

                fact_id = cls.generate_claim_id(
                    story_id,
                    revision_id,
                    entity_id,
                    fact.attribute,
                    fact.value,
                    evidence.supporting_text,
                    evidence.source_type
                )

                facts[fact_id] = {
                    "fact_id": fact_id,
                    "entity_id": entity_id,
                    "attribute": fact.attribute,
                    "value": fact.value,
                    "supporting_text": (
                        evidence.supporting_text
                    ),
                    "source_type": evidence.source_type,
                    "confidence": evidence.confidence
                }

        return list(facts.values())

    # ==========================================
    # CHARACTER FACT PERSISTENCE
    # ==========================================

    @classmethod
    def save_facts(
        cls,
        analysis: ChapterAnalysisResponse,
        user_id: UUID
    ) -> dict:

        facts = cls.prepare_facts(analysis)

        driver = get_neo4j_driver()

        with driver.session(
            database=settings.NEO4J_DATABASE
        ) as session:

            saved_count = session.execute_write(
                cls._save_facts_transaction,
                str(analysis.story_id),
                str(analysis.revision_id),
                str(user_id),
                facts
            )

        logger.info(
            "Saved %d character facts",
            saved_count
        )

        return {
            "facts_prepared": len(facts),
            "facts_saved": saved_count
        }

    @staticmethod
    def _save_facts_transaction(
        tx,
        story_id: str,
        revision_id: str,
        user_id: str,
        facts: list[dict]
    ) -> int:

        result = tx.run(
            """
            MATCH (s:Story {
                story_id: $story_id,
                user_id: $user_id
            })

            MATCH (s)-[:HAS_CHAPTER]->(:Chapter)
                  -[:HAS_REVISION]->(r:Revision {
                      revision_id: $revision_id
                  })

            UNWIND $facts AS item

            MATCH (r)-[:MENTIONS]->(e:Entity {
                entity_id: item.entity_id,
                story_id: $story_id
            })

            MERGE (f:Fact {
                fact_id: item.fact_id,
                story_id: $story_id
            })

            ON CREATE SET
                f.created_at = datetime()

            SET
                f.entity_id = item.entity_id,
                f.revision_id = $revision_id,
                f.attribute = item.attribute,
                f.value = item.value,
                f.supporting_text =
                    item.supporting_text,
                f.source_type = item.source_type,
                f.confidence = item.confidence,
                f.updated_at = datetime()

            MERGE (e)-[:HAS_FACT]->(f)

            MERGE (f)-[:SUPPORTED_BY]->(r)

            RETURN count(f) AS saved_count
            """,
            story_id=story_id,
            revision_id=revision_id,
            user_id=user_id,
            facts=facts
        )

        record = result.single()

        saved_count = (
            record["saved_count"] if record else 0
        )

        if saved_count != len(facts):

            raise RuntimeError(
                "Fact persistence mismatch: "
                f"expected {len(facts)}, "
                f"saved {saved_count}"
            )

        return saved_count