from uuid import uuid4
from unittest.mock import patch, MagicMock

from app.repositories.graph_rag_repository import (
    GraphRAGRepository
)


user_id = uuid4()

story_id = uuid4()

revision_id = uuid4()


record = {
    "entity_id": "test-elara",
    "name": "Elara",
    "normalized_name": "elara",
    "entity_type": "Character",
    "aliases": ["Princess Elara"],
    "revision_id": str(revision_id)
}


print("\n===== GRAPH REPOSITORY TEST =====")


with patch(
    "app.repositories.graph_rag_repository."
    "get_neo4j_driver"
) as mocked_driver:

    result = GraphRAGRepository.get_entity_candidates(
        user_id=user_id,
        story_id=story_id,
        allowed_revision_ids=[]
    )

    assert result == []

    mocked_driver.assert_not_called()

    print("Empty revision allowlist: PASSED")


with patch(
    "app.repositories.graph_rag_repository."
    "get_neo4j_driver"
) as mocked_driver:

    session = MagicMock()

    mocked_driver.return_value.session.return_value\
        .__enter__.return_value = session

    session.execute_read.return_value = [record]

    result = GraphRAGRepository.get_entity_candidates(
        user_id=user_id,
        story_id=story_id,
        allowed_revision_ids=[
            revision_id,
            revision_id
        ]
    )

    assert len(result) == 1

    assert result[0].name == "Elara"

    assert result[0].revision_id == revision_id

    parameters = (
        session.execute_read.call_args.args[1]
    )

    assert parameters["user_id"] == str(user_id)

    assert parameters["story_id"] == str(story_id)

    assert parameters["revision_ids"] == [
        str(revision_id)
    ]

    print("Entity candidate validation: PASSED")

    print("Ownership parameter binding: PASSED")

    print("Revision deduplication: PASSED")


with patch(
    "app.repositories.graph_rag_repository."
    "get_neo4j_driver"
) as mocked_driver:

    session = MagicMock()

    mocked_driver.return_value.session.return_value\
        .__enter__.return_value = session

    unauthorized_record = {
        **record,
        "revision_id": str(uuid4())
    }

    session.execute_read.return_value = [
        unauthorized_record
    ]

    try:

        GraphRAGRepository.get_entity_candidates(
            user_id=user_id,
            story_id=story_id,
            allowed_revision_ids=[revision_id]
        )

    except RuntimeError:

        print("Unexpected revision rejection: PASSED")

    else:

        raise AssertionError(
            "Unexpected revision was accepted"
        )


try:

    GraphRAGRepository.get_entity_candidates(
        user_id=user_id,
        story_id=story_id,
        allowed_revision_ids=[revision_id],
        limit=0
    )

except ValueError:

    print("Candidate limit validation: PASSED")

else:

    raise AssertionError("Invalid limit accepted")


print("\nALL GRAPH REPOSITORY TESTS PASSED")
