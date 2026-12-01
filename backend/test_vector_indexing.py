from tempfile import TemporaryDirectory
from uuid import uuid4
from unittest.mock import patch

import chromadb

from app.schemas.vector import VectorIndexRequest
from app.services.vector_index_service import VectorIndexService
from app.repositories.vector_repository import VectorRepository


content = (
    "Princess Elara was the daughter of King Aldric. "
    "She secretly loved Rowan, a royal knight. "
    "Prince Lucian betrayed Eldoria and joined "
    "the Shadow Brotherhood. "
    "Lord Varek led the Shadow Brotherhood. "
) * 20


with TemporaryDirectory() as directory:

    client = chromadb.EphemeralClient()

    collection = client.create_collection(
        name="plotline_vector_test_" + uuid4().hex,
        embedding_function=None,
        configuration={
            "hnsw": {
                "space": "cosine"
            }
        }
    )

    request = VectorIndexRequest(
        user_id=uuid4(),
        story_id=uuid4(),
        chapter_id=uuid4(),
        revision_id=uuid4(),
        chapter_number=1,
        content=content
    )

    with patch(
        "app.repositories.vector_repository."
        "get_narrative_collection",
        return_value=collection
    ):

        first = VectorIndexService.index_revision(request)

        print("\n===== VECTOR INDEXING TEST =====")

        print(first.model_dump_json(indent=2))

        assert first.indexed_count > 1

        assert first.chunk_count == first.indexed_count

        first_count = collection.count()

        assert first_count == first.indexed_count

        print("\nInitial indexing: PASSED")

        second = VectorIndexService.index_revision(request)

        assert collection.count() == first_count

        assert second.content_hash == first.content_hash

        print("Duplicate prevention: PASSED")

        stored = VectorRepository.get_revision_vectors(
            request.user_id,
            request.story_id,
            request.chapter_id,
            request.revision_id
        )

        for document, metadata in zip(
            stored["documents"],
            stored["metadatas"]
        ):

            assert document == request.content[
                metadata["start_offset"]:
                metadata["end_offset"]
            ]

        print("Source provenance: PASSED")

        unauthorized = VectorRepository.get_revision_vectors(
            uuid4(),
            request.story_id,
            request.chapter_id,
            request.revision_id
        )

        assert not unauthorized["ids"]

        print("User metadata isolation: PASSED")

        wrong_story = VectorRepository.get_revision_vectors(
            request.user_id,
            uuid4(),
            request.chapter_id,
            request.revision_id
        )

        assert not wrong_story["ids"]

        print("Story metadata isolation: PASSED")

        revised_request = request.model_copy(
            update={
                "revision_id": uuid4(),
                "content": (
                    request.content
                    + "Rowan returned to Eldoria."
                )
            }
        )

        revised = VectorIndexService.index_revision(
            revised_request
        )

        assert collection.count() == (
            first_count + revised.indexed_count
        )

        print("Revision history preservation: PASSED")

        original = VectorRepository.get_revision_vectors(
            request.user_id,
            request.story_id,
            request.chapter_id,
            request.revision_id
        )

        assert len(original["ids"]) == first_count

        print("Historical revision retrieval: PASSED")

        client.delete_collection(collection.name)

        print("\nALL VECTOR INDEXING TESTS PASSED")
