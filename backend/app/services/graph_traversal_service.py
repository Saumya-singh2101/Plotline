import logging

from uuid import UUID

from app.schemas.graph_rag import GraphEvidence

from app.repositories.graph_traversal_repository import (
    GraphTraversalRepository
)


logger = logging.getLogger(__name__)


class GraphTraversalService:

    MAX_DEPTH = 3

    MAX_VISITED_ENTITIES = 200

    MAX_EVIDENCE = 50

    @classmethod
    def traverse(
        cls,
        user_id: UUID,
        story_id: UUID,
        allowed_revision_ids: list[UUID],
        seed_entity_ids: list[str],
        max_depth: int = 2,
        top_k: int = 10
    ) -> list[GraphEvidence]:

        if not 1 <= max_depth <= cls.MAX_DEPTH:
            raise ValueError(
                "Invalid graph traversal depth"
            )

        if not 1 <= top_k <= cls.MAX_EVIDENCE:
            raise ValueError(
                "Invalid graph evidence limit"
            )

        if not allowed_revision_ids:
            return []

        seeds = list(
            dict.fromkeys(seed_entity_ids)
        )

        if len(seeds) > cls.MAX_VISITED_ENTITIES:
            raise ValueError("Too many graph seeds")

        if not seeds:
            return []

        frontier = set(seeds)

        visited = set(seeds)

        claims = {}

        for depth in range(1, max_depth + 1):

            if not frontier:
                break

            relationships = (
                GraphTraversalRepository.get_relationships(
                    user_id=user_id,
                    story_id=story_id,
                    allowed_revision_ids=allowed_revision_ids,
                    frontier_ids=sorted(frontier)
                )
            )

            next_frontier = set()

            for relationship in relationships:

                claim_id = relationship.claim_id

                if claim_id not in claims:

                    claims[claim_id] = GraphEvidence(
                        evidence_id=claim_id,
                        story_id=relationship.story_id,
                        chapter_id=relationship.chapter_id,
                        revision_id=relationship.revision_id,
                        chapter_number=(
                            relationship.chapter_number
                        ),
                        evidence_type="graph_relationship",
                        source_entity=relationship.source_name,
                        predicate=relationship.relationship_type,
                        target_value=relationship.target_name,
                        supporting_text=(
                            relationship.supporting_text
                        ),
                        source_type=relationship.source_type,
                        confidence=relationship.confidence,
                        hop_distance=depth,
                        rank=1
                    )

                endpoints = (
                    relationship.source_entity_id,
                    relationship.target_entity_id
                )

                for entity_id in endpoints:

                    if entity_id not in visited:

                        next_frontier.add(entity_id)

            remaining_capacity = (
                cls.MAX_VISITED_ENTITIES - len(visited)
            )

            if len(next_frontier) > remaining_capacity:

                logger.warning(
                    "Graph traversal entity limit reached"
                )

                next_frontier = set(
                    sorted(next_frontier)[
                        :remaining_capacity
                    ]
                )

            visited.update(next_frontier)

            frontier = next_frontier

            if len(visited) >= cls.MAX_VISITED_ENTITIES:
                break

        ranked = sorted(
            claims.values(),
            key=lambda item: (
                item.hop_distance,
                item.source_type != "explicit",
                -item.confidence,
                item.evidence_id
            )
        )[:top_k]

        for rank, item in enumerate(
            ranked,
            start=1
        ):

            item.rank = rank

        logger.info(
            "Graph traversal completed: "
            "seeds=%s visited=%s evidence=%s",
            len(seeds),
            len(visited),
            len(ranked)
        )

        return ranked
