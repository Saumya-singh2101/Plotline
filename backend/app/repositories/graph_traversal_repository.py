from uuid import UUID

from app.config import settings
from app.database.neo4j import get_neo4j_driver

from app.schemas.graph_traversal import (
    TraversalRelationship
)


class GraphTraversalRepository:

    MAX_RELATIONSHIPS = 500

    RELATIONSHIP_QUERY = """
        MATCH (story:Story {
            story_id: $story_id,
            user_id: $user_id
        })-->(chapter:Chapter)-->(revision:Revision)

        WHERE revision.revision_id IN $revision_ids

        AND revision.analysis_status = 'completed'

        MATCH (source:Entity)
            -[:SOURCE_OF]->(claim:RelationshipClaim)
            -[:TARGETS]->(target:Entity)

        MATCH (claim)-[:SUPPORTED_BY]->(revision)

        MATCH (revision)-[:MENTIONS]->(source)

        MATCH (revision)-[:MENTIONS]->(target)

        WHERE source.entity_id IN $frontier_ids

           OR target.entity_id IN $frontier_ids

        RETURN DISTINCT
            claim.claim_id AS claim_id,

            story.story_id AS story_id,

            chapter.chapter_id AS chapter_id,

            revision.revision_id AS revision_id,

            chapter.chapter_number AS chapter_number,

            source.entity_id AS source_entity_id,

            coalesce(
                source.name,
                source.label,
                source.normalized_name
            ) AS source_name,

            target.entity_id AS target_entity_id,

            coalesce(
                target.name,
                target.label,
                target.normalized_name
            ) AS target_name,

            claim.relationship_type AS relationship_type,

            claim.supporting_text AS supporting_text,

            claim.source_type AS source_type,

            claim.confidence AS confidence

        ORDER BY confidence DESC, claim_id

        LIMIT $limit
    """

    @classmethod
    def get_relationships(
        cls,
        user_id: UUID,
        story_id: UUID,
        allowed_revision_ids: list[UUID],
        frontier_ids: list[str],
        limit: int = MAX_RELATIONSHIPS
    ) -> list[TraversalRelationship]:

        if not 1 <= limit <= cls.MAX_RELATIONSHIPS:
            raise ValueError(
                "Invalid relationship retrieval limit"
            )

        if not allowed_revision_ids or not frontier_ids:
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
            "frontier_ids": list(
                dict.fromkeys(frontier_ids)
            ),
            "limit": limit
        }

        driver = get_neo4j_driver()

        with driver.session(
            database=settings.NEO4J_DATABASE
        ) as session:

            records = session.execute_read(
                cls._read_relationships,
                parameters
            )

        relationships = []

        allowed = set(allowed_revision_ids)

        frontier = set(frontier_ids)

        for record in records:

            relationship = (
                TraversalRelationship.model_validate(
                    record
                )
            )

            if relationship.story_id != story_id:
                raise RuntimeError(
                    "Graph story scope mismatch"
                )

            if relationship.revision_id not in allowed:
                raise RuntimeError(
                    "Graph revision scope mismatch"
                )

            if not (
                relationship.source_entity_id in frontier
                or relationship.target_entity_id in frontier
            ):
                raise RuntimeError(
                    "Graph frontier scope mismatch"
                )

            relationships.append(relationship)

        return relationships

    @classmethod
    def _read_relationships(
        cls,
        transaction,
        parameters: dict
    ) -> list[dict]:

        result = transaction.run(
            cls.RELATIONSHIP_QUERY,
            **parameters
        )

        return [
            record.data()
            for record in result
        ]
