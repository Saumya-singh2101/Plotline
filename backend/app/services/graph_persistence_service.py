import logging

from uuid import UUID

from app.config import settings

from app.database.neo4j import get_neo4j_driver

from app.repositories.graph_repository import (
    GraphRepository
)

from app.repositories.graph_claim_repository import (
    GraphClaimRepository
)

from app.schemas.analysis import ChapterAnalysisResponse


logger = logging.getLogger(__name__)


class GraphPersistenceService:

    @classmethod
    def persist_analysis(
        cls,
        analysis: ChapterAnalysisResponse,
        user_id: UUID
    ) -> dict:

        driver = get_neo4j_driver()

        with driver.session(
            database=settings.NEO4J_DATABASE
        ) as session:

            result = session.execute_write(
                cls._persist_transaction,
                analysis,
                str(user_id)
            )

        logger.info(
            "Graph persisted successfully: %s",
            result
        )

        return result

    @staticmethod
    def _persist_transaction(
        tx,
        analysis: ChapterAnalysisResponse,
        user_id: str
    ) -> dict:

        import json

        from app.utils.name_normalizer import (
            NameNormalizer
        )

        story_id = str(analysis.story_id)
        chapter_id = str(analysis.chapter_id)
        revision_id = str(analysis.revision_id)

        entities = []

        for entity in (
            analysis.entity_resolution.resolved_entities
        ):

            entity_id = GraphRepository.generate_entity_id(
                story_id,
                revision_id,
                entity.entity_type.value,
                entity.normalized_name
            )

            names = {
                NameNormalizer.normalize(name)
                for name in [
                    entity.canonical_name,
                    *entity.original_names
                ]
            }

            evidence = [
                item.model_dump(mode="json")
                for original in analysis.entities
                if (
                    original.entity_type == entity.entity_type
                    and NameNormalizer.normalize(
                        original.name
                    ) in names
                )
                for item in original.evidence
            ]

            profiles = [
                character.model_dump(mode="json")
                for character in analysis.characters
                if (
                    entity.entity_type.value == "Character"
                    and NameNormalizer.normalize(
                        character.name
                    ) in names
                )
            ]

            entities.append({
                "entity_id": entity_id,
                "canonical_name": entity.canonical_name,
                "normalized_name": entity.normalized_name,
                "entity_type": entity.entity_type.value,
                "aliases": entity.aliases,
                "original_names": entity.original_names,
                "description": entity.description,
                "evidence_json": json.dumps(
                    evidence,
                    ensure_ascii=False
                ),
                "profiles_json": json.dumps(
                    profiles,
                    ensure_ascii=False
                )
            })

        claims = (
            GraphClaimRepository.prepare_relationships(
                analysis
            )
        )

        facts = GraphClaimRepository.prepare_facts(
            analysis
        )

        # Establish metadata and lock the revision
        # before replacing its extraction snapshot.

        GraphRepository._save_entities_transaction(
            tx,
            story_id,
            chapter_id,
            analysis.chapter_number,
            revision_id,
            user_id,
            []
        )

        tx.run(
            """
            MATCH (s:Story {
                story_id: $story_id,
                user_id: $user_id
            })-[:HAS_CHAPTER]->(:Chapter {
                chapter_id: $chapter_id
            })-[:HAS_REVISION]->(r:Revision {
                revision_id: $revision_id
            })

            SET r.updated_at = datetime()

            RETURN r.revision_id AS revision_id
            """,
            story_id=story_id,
            chapter_id=chapter_id,
            revision_id=revision_id,
            user_id=user_id
        ).single(strict=True)

        # Remove previous claims for this revision.

        tx.run(
            """
            MATCH (s:Story {
                story_id: $story_id,
                user_id: $user_id
            })-[:HAS_CHAPTER]->(:Chapter)
              -[:HAS_REVISION]->(r:Revision {
                  revision_id: $revision_id
              })

            MATCH (n)-[:SUPPORTED_BY]->(r)

            WHERE
                n.story_id = $story_id
                AND (n:Fact OR n:RelationshipClaim)

            DETACH DELETE n
            """,
            story_id=story_id,
            revision_id=revision_id,
            user_id=user_id
        ).consume()

        # Remove the old revision-scoped entities.

        tx.run(
            """
            MATCH (s:Story {
                story_id: $story_id,
                user_id: $user_id
            })-[:HAS_CHAPTER]->(:Chapter)
              -[:HAS_REVISION]->(r:Revision {
                  revision_id: $revision_id
              })

            MATCH (r)-[:MENTIONS]->(e:Entity {
                story_id: $story_id
            })

            DETACH DELETE e
            """,
            story_id=story_id,
            revision_id=revision_id,
            user_id=user_id
        ).consume()

        # Save the new extraction snapshot.

        entity_count = (
            GraphRepository._save_entities_transaction(
                tx,
                story_id,
                chapter_id,
                analysis.chapter_number,
                revision_id,
                user_id,
                entities
            )
        )

        if entity_count != len(entities):

            raise RuntimeError(
                "Entity persistence count mismatch"
            )

        relationship_count = (
            GraphClaimRepository
            ._save_relationships_transaction(
                tx,
                story_id,
                revision_id,
                user_id,
                claims
            )
        )

        fact_count = (
            GraphClaimRepository
            ._save_facts_transaction(
                tx,
                story_id,
                revision_id,
                user_id,
                facts
            )
        )

        tx.run(
            """
            MATCH (s:Story {
                story_id: $story_id,
                user_id: $user_id
            })-[:HAS_CHAPTER]->(:Chapter)
              -[:HAS_REVISION]->(r:Revision {
                  revision_id: $revision_id
              })

            SET
                r.analysis_status = 'completed',
                r.model_used = $model_used,
                r.analyzed_at = datetime(),
                r.entity_count = $entity_count,
                r.relationship_count = $relationship_count,
                r.fact_count = $fact_count
            """,
            story_id=story_id,
            revision_id=revision_id,
            user_id=user_id,
            model_used=analysis.model_used,
            entity_count=entity_count,
            relationship_count=relationship_count,
            fact_count=fact_count
        ).consume()

        return {
            "status": "completed",
            "story_id": story_id,
            "chapter_id": chapter_id,
            "revision_id": revision_id,
            "entities_saved": entity_count,
            "relationship_claims_saved": relationship_count,
            "facts_saved": fact_count
        }