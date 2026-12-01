import math

from time import perf_counter

from app.database.chroma import EMBEDDING_MODEL

from app.schemas.retrieval import (
    RetrievalRequest,
    RetrievalResponse,
    RetrievedChunk
)

from app.services.embedding_service import EmbeddingService

from app.repositories.vector_search_repository import (
    VectorSearchRepository
)


class RetrievalService:

    @staticmethod
    def distance_to_similarity(distance: float) -> float:

        if not math.isfinite(distance):
            raise ValueError("Invalid cosine distance")

        if not -1e-5 <= distance <= 2.00001:
            raise ValueError("Cosine distance out of range")

        distance = max(0.0, min(2.0, distance))

        return 1.0 - distance

    @classmethod
    def retrieve(
        cls,
        request: RetrievalRequest
    ) -> RetrievalResponse:

        start = perf_counter()

        query = request.query.strip()

        if not query:
            raise ValueError("Search query cannot be empty")

        embedding_start = perf_counter()

        query_embedding = EmbeddingService.embed_text(
            query
        )

        embedding_time = (
            perf_counter() - embedding_start
        )

        search_start = perf_counter()

        raw_results = VectorSearchRepository.search(
            query_embedding=query_embedding,
            user_id=request.user_id,
            story_id=request.story_id,
            top_k=request.top_k,
            chapter_id=request.chapter_id,
            revision_id=request.revision_id,
            allowed_revision_ids=request.allowed_revision_ids
        )

        search_time = perf_counter() - search_start

        ids = raw_results["ids"][0]

        documents = raw_results["documents"][0]

        metadatas = raw_results["metadatas"][0]

        distances = raw_results["distances"][0]

        if not (
            len(ids)
            == len(documents)
            == len(metadatas)
            == len(distances)
        ):
            raise RuntimeError(
                "Inconsistent vector search response"
            )

        results = []

        for vector_id, text, metadata, distance in zip(
            ids,
            documents,
            metadatas,
            distances
        ):

            if text is None or metadata is None:
                raise RuntimeError(
                    "Incomplete vector search result"
                )

            if metadata.get("user_id") != str(
                request.user_id
            ):
                raise RuntimeError(
                    "Retrieval ownership mismatch"
                )

            if metadata.get("story_id") != str(
                request.story_id
            ):
                raise RuntimeError(
                    "Retrieval story mismatch"
                )

            if (
                request.chapter_id is not None
                and metadata.get("chapter_id")
                != str(request.chapter_id)
            ):
                raise RuntimeError(
                    "Retrieval chapter mismatch"
                )

            if (
                request.revision_id is not None
                and metadata.get("revision_id")
                != str(request.revision_id)
            ):
                raise RuntimeError(
                    "Retrieval revision mismatch"
                )

            similarity = cls.distance_to_similarity(
                float(distance)
            )

            if (
                request.min_similarity is not None
                and similarity < request.min_similarity
            ):
                continue

            results.append(
                RetrievedChunk(
                    vector_id=vector_id,
                    story_id=metadata["story_id"],
                    chapter_id=metadata["chapter_id"],
                    revision_id=metadata["revision_id"],
                    chapter_number=metadata["chapter_number"],
                    chunk_index=metadata["chunk_index"],
                    text=text,
                    token_count=metadata["token_count"],
                    start_offset=metadata["start_offset"],
                    end_offset=metadata["end_offset"],
                    distance=max(
                        0.0,
                        min(2.0, float(distance))
                    ),
                    similarity=similarity,
                    rank=len(results) + 1
                )
            )

        results.sort(
            key=lambda result: (
                -result.similarity,
                result.vector_id
            )
        )

        for rank, result in enumerate(results, start=1):
            result.rank = rank

        return RetrievalResponse(
            story_id=request.story_id,
            query=query,
            requested_top_k=request.top_k,
            total_results=len(results),
            embedding_model=EMBEDDING_MODEL,
            embedding_time_seconds=round(
                embedding_time, 4
            ),
            search_time_seconds=round(
                search_time, 4
            ),
            processing_time_seconds=round(
                perf_counter() - start, 4
            ),
            results=results
        )

