from uuid import uuid4
from unittest.mock import patch

import chromadb

from app.schemas.vector import VectorIndexRequest

from app.schemas.retrieval import RetrievalRequest

from app.services.vector_index_service import (
    VectorIndexService
)

from app.services.retrieval_service import (
    RetrievalService
)


client = chromadb.EphemeralClient()

collection = client.create_collection(
    name="plotline_retrieval_test_" + uuid4().hex,
    embedding_function=None,
    configuration={
        "hnsw": {
            "space": "cosine"
        }
    }
)

user_id = uuid4()

story_id = uuid4()

passages = [
    (
        "Prince Lucian betrayed Eldoria and joined "
        "the Shadow Brotherhood."
    ),
    (
        "Princess Elara secretly loved Rowan, "
        "a courageous royal knight."
    ),
    (
        "The kingdom celebrated its annual harvest "
        "festival with music and dancing."
    )
]

requests = []

try:

    with patch(
        "app.repositories.vector_repository."
        "get_narrative_collection",
        return_value=collection
    ), patch(
        "app.repositories.vector_search_repository."
        "get_narrative_collection",
        return_value=collection
    ):

        for number, passage in enumerate(
            passages,
            start=1
        ):

            request = VectorIndexRequest(
                user_id=user_id,
                story_id=story_id,
                chapter_id=uuid4(),
                revision_id=uuid4(),
                chapter_number=number,
                content=passage
            )

            requests.append(request)

            VectorIndexService.index_revision(request)

        print("\n===== PLOTLINE RETRIEVAL TEST =====")

        query = "Who committed treachery against Eldoria?"

        search_request = RetrievalRequest(
            user_id=user_id,
            story_id=story_id,
            query=query,
            top_k=3
        )

        result = RetrievalService.retrieve(
            search_request
        )

        print("\nQuery:", query)

        for item in result.results:

            print("\nRank:", item.rank)

            print(
                "Similarity:",
                round(item.similarity, 4)
            )

            print("Text:", item.text)

        assert result.total_results == 3

        assert "Lucian" in result.results[0].text

        print("\nSemantic ranking: PASSED")

        assert all(
            a.similarity >= b.similarity
            for a, b in zip(
                result.results,
                result.results[1:]
            )
        )

        print("Result ordering: PASSED")

        assert all(
            -1.0 <= item.similarity <= 1.0
            for item in result.results
        )

        print("Similarity range: PASSED")

        wrong_user = RetrievalService.retrieve(
            search_request.model_copy(
                update={"user_id": uuid4()}
            )
        )

        assert wrong_user.total_results == 0

        print("User isolation: PASSED")

        wrong_story = RetrievalService.retrieve(
            search_request.model_copy(
                update={"story_id": uuid4()}
            )
        )

        assert wrong_story.total_results == 0

        print("Story isolation: PASSED")

        foreign_request = requests[0].model_copy(
            update={"user_id": uuid4()}
        )

        VectorIndexService.index_revision(
            foreign_request
        )

        isolated = RetrievalService.retrieve(
            search_request
        )

        assert isolated.total_results == 3

        assert {
            item.vector_id for item in isolated.results
        } == {
            item.vector_id for item in result.results
        }

        print("Cross-user contamination test: PASSED")

        chapter_filtered = RetrievalService.retrieve(
            search_request.model_copy(
                update={
                    "chapter_id": requests[1].chapter_id
                }
            )
        )

        assert chapter_filtered.total_results == 1

        assert (
            chapter_filtered.results[0].chapter_id
            == requests[1].chapter_id
        )

        print("Chapter filtering: PASSED")

        revision_filtered = RetrievalService.retrieve(
            search_request.model_copy(
                update={
                    "revision_id": requests[0].revision_id
                }
            )
        )

        assert revision_filtered.total_results == 1

        assert (
            revision_filtered.results[0].revision_id
            == requests[0].revision_id
        )

        print("Revision filtering: PASSED")

        top_one = RetrievalService.retrieve(
            search_request.model_copy(
                update={"top_k": 1}
            )
        )

        assert top_one.total_results == 1

        print("Top-k validation: PASSED")

        threshold_result = RetrievalService.retrieve(
            search_request.model_copy(
                update={"min_similarity": 0.5}
            )
        )

        assert all(
            item.similarity >= 0.5
            for item in threshold_result.results
        )

        print("Similarity threshold: PASSED")

        print(
            "\nEmbedding time:",
            result.embedding_time_seconds,
            "seconds"
        )

        print(
            "Vector search time:",
            result.search_time_seconds,
            "seconds"
        )

        print(
            "Total retrieval time:",
            result.processing_time_seconds,
            "seconds"
        )

        print("\nALL RETRIEVAL TESTS PASSED")

finally:

    client.delete_collection(collection.name)
