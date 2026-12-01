from uuid import uuid4
from unittest.mock import patch

from app.schemas.graph_traversal import (
    TraversalRelationship
)

from app.services.graph_traversal_service import (
    GraphTraversalService
)


user_id = uuid4()
story_id = uuid4()
chapter_id = uuid4()
revision_id = uuid4()


def relationship(
    claim_id,
    source,
    target,
    predicate
):

    return TraversalRelationship(
        claim_id=claim_id,
        story_id=story_id,
        chapter_id=chapter_id,
        revision_id=revision_id,
        chapter_number=1,
        source_entity_id=source,
        source_name=source,
        target_entity_id=target,
        target_name=target,
        relationship_type=predicate,
        supporting_text=(
            f"{source} {predicate} {target}"
        ),
        source_type="explicit",
        confidence=0.95
    )


relationships = [
    relationship(
        "claim-1",
        "Elara",
        "Lucian",
        "SIBLING_OF"
    ),

    relationship(
        "claim-2",
        "Lucian",
        "Eldoria",
        "BETRAYED"
    ),

    relationship(
        "claim-3",
        "Eldoria",
        "Aldric",
        "TEST_CONNECTION"
    ),

    relationship(
        "claim-4",
        "Lucian",
        "Elara",
        "SIBLING_OF"
    )
]


def mock_retrieval(**kwargs):

    frontier = set(
        kwargs["frontier_ids"]
    )

    return [
        item
        for item in relationships
        if (
            item.source_entity_id in frontier
            or item.target_entity_id in frontier
        )
    ]


def traverse(depth, top_k=10):

    return GraphTraversalService.traverse(
        user_id=user_id,
        story_id=story_id,
        allowed_revision_ids=[revision_id],
        seed_entity_ids=["Elara"],
        max_depth=depth,
        top_k=top_k
    )


print("\n===== GRAPH TRAVERSAL TEST =====")


with patch(
    "app.services.graph_traversal_service."
    "GraphTraversalRepository.get_relationships",
    side_effect=mock_retrieval
):

    one_hop = traverse(1)

    assert len(one_hop) == 2

    assert all(
        item.hop_distance == 1
        for item in one_hop
    )

    print("Single-hop traversal: PASSED")


    two_hops = traverse(2)

    assert len(two_hops) == 3

    assert any(
        item.target_value == "Eldoria"
        and item.hop_distance == 2
        for item in two_hops
    )

    print("Two-hop traversal: PASSED")


    three_hops = traverse(3)

    assert len(three_hops) == 4

    assert any(
        item.hop_distance == 3
        for item in three_hops
    )

    print("Three-hop traversal: PASSED")


    assert len({
        item.evidence_id
        for item in three_hops
    }) == len(three_hops)

    print("Cycle and duplicate handling: PASSED")


    assert len(traverse(3, top_k=1)) == 1

    print("Evidence limit: PASSED")


    assert all(
        item.revision_id == revision_id
        for item in three_hops
    )

    print("Revision propagation: PASSED")


    betrayal = next(
        item for item in three_hops
        if item.predicate == "BETRAYED"
    )

    assert betrayal.source_entity == "Lucian"

    assert betrayal.target_value == "Eldoria"

    print("Relationship direction preservation: PASSED")


with patch(
    "app.services.graph_traversal_service."
    "GraphTraversalRepository.get_relationships"
) as mocked:

    empty = GraphTraversalService.traverse(
        user_id=user_id,
        story_id=story_id,
        allowed_revision_ids=[],
        seed_entity_ids=["Elara"]
    )

    assert empty == []

    mocked.assert_not_called()

    print("Empty revision scope: PASSED")


try:

    traverse(4)

except ValueError:

    print("Depth limit validation: PASSED")

else:

    raise AssertionError(
        "Invalid traversal depth accepted"
    )


print("\nALL GRAPH TRAVERSAL TESTS PASSED")
