import json
import logging

from uuid import UUID, uuid5, NAMESPACE_URL

from app.config import settings

from app.database.neo4j import get_neo4j_driver

from app.schemas.analysis import ChapterAnalysisResponse

from app.utils.name_normalizer import NameNormalizer


logger = logging.getLogger(__name__)


class GraphRepository:

    @staticmethod
    def generate_entity_id(
        story_id: str,
        revision_id: str,
        entity_type: str,
        normalized_name: str
    ) -> str:

        identity = json.dumps([
            story_id,
            revision_id,
            entity_type,
            normalized_name
        ])

        return str(
            uuid5(NAMESPACE_URL, identity)
        )

    @classmethod
    def save_entities(
        cls,
        analysis: ChapterAnalysisResponse,
        user_id: UUID
    ) -> dict:

        driver = get_neo4j_driver()

        story_id = str(analysis.story_id)

        chapter_id = str(analysis.chapter_id)

        revision_id = str(analysis.revision_id)

        entities = []

        for entity in (
            analysis.entity_resolution.resolved_entities
        ):

            entity_type = entity.entity_type.value

            entity_id = cls.generate_entity_id(
                story_id,
                revision_id,
                entity_type,
                entity.normalized_name
            )

            original_names = {
                NameNormalizer.normalize(name)
                for name in [
                    entity.canonical_name,
                    *entity.original_names
                ]
            }

            evidence = []

            for original in analysis.entities:

                if (
                    original.entity_type == entity.entity_type
                    and NameNormalizer.normalize(
                        original.name
                    ) in original_names
                ):

                    evidence.extend(
                        item.model_dump(mode="json")
                        for item in original.evidence
                    )

            character_profiles = []

            if entity_type == "Character":

                character_profiles = [
                    character.model_dump(mode="json")
                    for character in analysis.characters
                    if NameNormalizer.normalize(
                        character.name
                    ) in original_names
                ]

            entities.append({
                "entity_id": entity_id,
                "canonical_name": entity.canonical_name,
                "normalized_name": entity.normalized_name,
                "entity_type": entity_type,
                "aliases": entity.aliases,
                "original_names": entity.original_names,
                "description": entity.description,
                "evidence_json": json.dumps(
                    evidence,
                    ensure_ascii=False
                ),
                "profiles_json": json.dumps(
                    character_profiles,
                    ensure_ascii=False
                )
            })

        with driver.session(
            database=settings.NEO4J_DATABASE
        ) as session:

            saved_count = session.execute_write(
                cls._save_entities_transaction,
                story_id,
                chapter_id,
                analysis.chapter_number,
                revision_id,
                str(user_id),
                entities
            )

        logger.info(
            "Saved %d graph entities for revision %s",
            saved_count,
            revision_id
        )

        return {
            "story_id": story_id,
            "chapter_id": chapter_id,
            "revision_id": revision_id,
            "entities_saved": saved_count
        }

    @staticmethod
    def _save_entities_transaction(
        tx,
        story_id: str,
        chapter_id: str,
        chapter_number: int,
        revision_id: str,
        user_id: str,
        entities: list[dict]
    ) -> int:

        tx.run(
            """
            MERGE (s:Story {
                story_id: $story_id,
                user_id: $user_id
            })

            ON CREATE SET
                s.created_at = datetime()

            SET s.updated_at = datetime()

            MERGE (c:Chapter {
                chapter_id: $chapter_id,
                story_id: $story_id
            })

            SET c.chapter_number = $chapter_number

            MERGE (s)-[:HAS_CHAPTER]->(c)

            MERGE (r:Revision {
                revision_id: $revision_id,
                chapter_id: $chapter_id,
                story_id: $story_id
            })

            ON CREATE SET
                r.created_at = datetime()

            MERGE (c)-[:HAS_REVISION]->(r)
            """,
            story_id=story_id,
            chapter_id=chapter_id,
            chapter_number=chapter_number,
            revision_id=revision_id,
            user_id=user_id
        ).consume()

        result = tx.run(
            """
            MATCH (s:Story {
                story_id: $story_id,
                user_id: $user_id
            })

            MATCH (s)-[:HAS_CHAPTER]->(c:Chapter)
                  -[:HAS_REVISION]->(r:Revision {
                      revision_id: $revision_id
                  })

            UNWIND $entities AS item

            MERGE (e:Entity {
                entity_id: item.entity_id,
                story_id: $story_id
            })

            ON CREATE SET
                e.created_at = datetime()

            SET
                e.canonical_name = item.canonical_name,
                e.normalized_name = item.normalized_name,
                e.entity_type = item.entity_type,
                e.aliases = item.aliases,
                e.original_names = item.original_names,
                e.description = item.description,
                e.updated_at = datetime()

            MERGE (s)-[:HAS_ENTITY]->(e)

            MERGE (r)-[m:MENTIONS]->(e)

            SET
                m.evidence_json = item.evidence_json,
                m.profiles_json = item.profiles_json

            RETURN count(e) AS saved_count
            """,
            story_id=story_id,
            revision_id=revision_id,
            user_id=user_id,
            entities=entities
        )

        record = result.single()

        return record["saved_count"] if record else 0