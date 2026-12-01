import logging

from uuid import UUID

from app.config import settings

from app.database.neo4j import get_neo4j_driver

from app.schemas.query_understanding import (
    EntityCandidate
)


logger = logging.getLogger(__name__)


class GraphRAGRepository:

    MAX_ENTITY_CANDIDATES = 5000

    ENTITY_QUERY = """
        MATCH (story:Story {
            story_id: $story_id,
            user_id: $user_id
        })

        MATCH (revision:Revision)-[:MENTIONS]->(entity:Entity)

        WHERE revision.revision_id IN $revision_ids

        AND revision.analysis_status = 'completed'

        AND entity.story_id = $story_id

        RETURN DISTINCT
            entity.entity_id AS entity_id,
            coalesce(
                entity.name,
                entity.label,
                entity.normalized_name
            ) AS name,
            entity.entity_type AS entity_type,
            entity.normalized_name AS normalized_name,
            coalesce(entity.aliases, []) AS aliases,
            revision.revision_id AS revision_id

        ORDER BY normalized_name, revision_id, entity_id

        LIMIT $limit
    """

    @classmethod
    def get_entity_candidates(
        cls,
        user_id: UUID,
        story_id: UUID,
        allowed_revision_ids: list[UUID],
        limit: int = MAX_ENTITY_CANDIDATES
    ) -> list[EntityCandidate]:

        if not 1 <= limit <= cls.MAX_ENTITY_CANDIDATES:
            raise ValueError(
                "Invalid entity candidate limit"
            )

        if not allowed_revision_ids:
            return []

        revision_ids = list(
            dict.fromkeys(
                str(value)
                for value in allowed_revision_ids
            )
        )

        parameters = {
            "user_id": str(user_id),
            "story_id": str(story_id),
            "revision_ids": revision_ids,
            "limit": limit
        }

        driver = get_neo4j_driver()

        with driver.session(
            database=settings.NEO4J_DATABASE
        ) as session:

            records = session.execute_read(
                cls._read_entities,
                parameters
            )

        candidates = []

        allowed = set(revision_ids)

        for record in records:

            if str(record["revision_id"]) not in allowed:
                raise RuntimeError(
                    "Unauthorized graph revision returned"
                )

            candidates.append(
                EntityCandidate.model_validate(record)
            )

        logger.info(
            "Graph entity candidates retrieved: "
            "story=%s count=%s",
            story_id,
            len(candidates)
        )

        if len(candidates) == limit:

            logger.warning(
                "Graph entity candidate limit reached: "
                "story=%s limit=%s",
                story_id,
                limit
            )

        return candidates

    @classmethod
    def _read_entities(
        cls,
        transaction,
        parameters: dict
    ) -> list[dict]:

        result = transaction.run(
            cls.ENTITY_QUERY,
            **parameters
        )

        return [
            record.data()
            for record in result
        ]
