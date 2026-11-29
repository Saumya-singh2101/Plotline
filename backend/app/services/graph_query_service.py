import logging

from uuid import UUID

from app.config import settings
from app.database.neo4j import get_neo4j_driver

from app.schemas.graph import (
    GraphNode,
    GraphEdge,
    StoryGraphResponse
)


logger = logging.getLogger(__name__)


class GraphQueryService:

    @classmethod
    def get_story_graph(
        cls,
        story_id: UUID,
        user_id: UUID
    ) -> StoryGraphResponse:

        driver = get_neo4j_driver()

        with driver.session(
            database=settings.NEO4J_DATABASE
        ) as session:

            nodes, edges = session.execute_read(
                cls._read_graph_transaction,
                str(story_id),
                str(user_id)
            )

        logger.info(
            "Retrieved graph: %d nodes, %d edges",
            len(nodes),
            len(edges)
        )

        return StoryGraphResponse(
            story_id=str(story_id),
            node_count=len(nodes),
            edge_count=len(edges),
            nodes=nodes,
            edges=edges
        )

    @staticmethod
    def _read_graph_transaction(
        tx,
        story_id: str,
        user_id: str
    ) -> tuple[list[GraphNode], list[GraphEdge]]:

        # Retrieve graph entities.

        node_result = tx.run(
            """
            MATCH (s:Story {
                story_id: $story_id,
                user_id: $user_id
            })-[:HAS_CHAPTER]->(c:Chapter)
              -[:HAS_REVISION]->(r:Revision)
              -[:MENTIONS]->(e:Entity)

            WHERE e.story_id = $story_id
              AND r.analysis_status = 'completed'

            RETURN DISTINCT
                e.entity_id AS id,
                e.canonical_name AS label,
                e.entity_type AS entity_type,
                e.normalized_name AS normalized_name,
                coalesce(e.aliases, []) AS aliases,
                e.description AS description,
                r.revision_id AS revision_id,
                c.chapter_id AS chapter_id,
                c.chapter_number AS chapter_number

            ORDER BY chapter_number, label, id
            """,
            story_id=story_id,
            user_id=user_id
        )

        nodes = [
            GraphNode.model_validate(record.data())
            for record in node_result
        ]

        # Retrieve evidence-backed relationships.

        edge_result = tx.run(
            """
            MATCH (s:Story {
                story_id: $story_id,
                user_id: $user_id
            })-[:HAS_CHAPTER]->(:Chapter)
              -[:HAS_REVISION]->(r:Revision)

            WHERE r.analysis_status = 'completed'

            MATCH (r)-[:MENTIONS]->(source:Entity)
                  -[:SOURCE_OF]->(claim:RelationshipClaim)
                  -[:TARGETS]->(target:Entity)

            MATCH (claim)-[:SUPPORTED_BY]->(r)

            MATCH (r)-[:MENTIONS]->(target)

            WHERE
                claim.story_id = $story_id
                AND source.story_id = $story_id
                AND target.story_id = $story_id

            RETURN DISTINCT
                claim.claim_id AS id,
                source.entity_id AS source,
                target.entity_id AS target,
                claim.relationship_type AS relationship_type,
                claim.description AS description,
                claim.temporal_status AS temporal_status,
                claim.supporting_text AS supporting_text,
                claim.source_type AS source_type,
                claim.confidence AS confidence,
                r.revision_id AS revision_id

            ORDER BY relationship_type, id
            """,
            story_id=story_id,
            user_id=user_id
        )

        edges = [
            GraphEdge.model_validate(record.data())
            for record in edge_result
        ]

        return nodes, edges