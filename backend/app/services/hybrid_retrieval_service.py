from concurrent.futures import ThreadPoolExecutor
from time import perf_counter

from pydantic import BaseModel, Field

from app.schemas.graph_rag import (
    InternalGraphRAGRequest,
    GraphEvidence,
    MatchedEntity
)

from app.schemas.retrieval import (
    RetrievalRequest,
    RetrievedChunk
)

from app.repositories.graph_rag_repository import (
    GraphRAGRepository
)

from app.services.query_understanding_service import (
    QueryUnderstandingService
)

from app.services.graph_traversal_service import (
    GraphTraversalService
)

from app.services.retrieval_service import RetrievalService


class HybridRetrievalResult(BaseModel):

    vector_results: list[RetrievedChunk] = Field(
        default_factory=list
    )

    graph_results: list[GraphEvidence] = Field(
        default_factory=list
    )

    matched_entities: list[MatchedEntity] = Field(
        default_factory=list
    )

    vector_retrieval_seconds: float = 0.0

    graph_retrieval_seconds: float = 0.0

    query_understanding_seconds: float = 0.0

    total_seconds: float = 0.0

    warnings: list[str] = Field(
        default_factory=list
    )


class HybridRetrievalService:

    @staticmethod
    def retrieve_vector(request):

        start = perf_counter()

        result = RetrievalService.retrieve(
            RetrievalRequest(
                user_id=request.user_id,
                story_id=request.story_id,
                query=request.query,
                top_k=request.vector_top_k,
                allowed_revision_ids=(
                    request.allowed_revision_ids
                )
            )
        )

        return (
            result.results,
            perf_counter() - start
        )

    @staticmethod
    def retrieve_graph(request):

        start = perf_counter()

        candidates = (
            GraphRAGRepository.get_entity_candidates(
                user_id=request.user_id,
                story_id=request.story_id,
                allowed_revision_ids=(
                    request.allowed_revision_ids
                )
            )
        )

        understanding = (
            QueryUnderstandingService.understand(
                request.query,
                candidates
            )
        )

        understanding_time = perf_counter() - start

        traversal_start = perf_counter()

        evidence = GraphTraversalService.traverse(
            user_id=request.user_id,
            story_id=request.story_id,
            allowed_revision_ids=(
                request.allowed_revision_ids
            ),
            seed_entity_ids=[
                entity.entity_id
                for entity in understanding.matched_entities
            ],
            max_depth=request.max_graph_depth,
            top_k=request.graph_top_k
        )

        return (
            evidence,
            understanding.matched_entities,
            understanding.warnings,
            understanding_time,
            perf_counter() - traversal_start
        )

    @classmethod
    def retrieve(
        cls,
        request: InternalGraphRAGRequest
    ) -> HybridRetrievalResult:

        start = perf_counter()

        result = HybridRetrievalResult()

        if not request.allowed_revision_ids:

            result.warnings.append(
                "No authorized revisions available"
            )

            return result

        with ThreadPoolExecutor(max_workers=2) as executor:

            vector_future = None

            graph_future = None

            if request.mode in ("vector", "hybrid"):

                vector_future = executor.submit(
                    cls.retrieve_vector,
                    request
                )

            if request.mode in ("graph", "hybrid"):

                graph_future = executor.submit(
                    cls.retrieve_graph,
                    request
                )

            if vector_future is not None:

                (
                    result.vector_results,
                    result.vector_retrieval_seconds
                ) = vector_future.result()

            if graph_future is not None:

                (
                    result.graph_results,
                    result.matched_entities,
                    warnings,
                    result.query_understanding_seconds,
                    result.graph_retrieval_seconds
                ) = graph_future.result()

                result.warnings.extend(warnings)

        allowed = set(request.allowed_revision_ids)

        for item in (
            result.vector_results + result.graph_results
        ):

            if item.story_id != request.story_id:
                raise RuntimeError("Story scope mismatch")

            if item.revision_id not in allowed:
                raise RuntimeError("Revision scope mismatch")

        result.total_seconds = round(
            perf_counter() - start,
            4
        )

        return result
