from time import perf_counter

from app.schemas.graph_rag import (
    InternalGraphRAGRequest,
    GraphRAGResponse,
    GraphRAGTimings
)

from app.workflows.graph_rag_workflow import (
    graph_rag_workflow
)


class GraphRAGService:

    @classmethod
    def answer(
        cls,
        request: InternalGraphRAGRequest
    ) -> GraphRAGResponse:

        start = perf_counter()

        result = graph_rag_workflow.invoke({
            "request": request
        })

        if result.get("status") != "completed":
            raise RuntimeError(
                "GraphRAG workflow did not complete"
            )

        retrieval = result["retrieval"]
        context = result["context"]
        generated = result["generated_answer"]

        used_ids = set(generated.citation_ids)

        citations = [
            citation
            for citation in context.citations
            if citation.citation_id in used_ids
        ]

        warnings = list(dict.fromkeys(
            retrieval.warnings
            + context.warnings
            + generated.warnings
        ))

        return GraphRAGResponse(
            story_id=request.story_id,
            query=request.query,
            mode=request.mode,
            answer=generated.answer,
            answer_status=generated.answer_status,
            matched_entities=retrieval.matched_entities,
            vector_result_count=len(
                retrieval.vector_results
            ),
            graph_result_count=len(
                retrieval.graph_results
            ),
            fused_result_count=len(
                result["fused_evidence"]
            ),
            evidence=context.included_evidence,
            citations=citations,
            context_token_count=context.token_count,
            model_used=generated.model_used,
            timings=GraphRAGTimings(
                query_understanding_seconds=(
                    retrieval.query_understanding_seconds
                ),
                vector_retrieval_seconds=(
                    retrieval.vector_retrieval_seconds
                ),
                graph_retrieval_seconds=(
                    retrieval.graph_retrieval_seconds
                ),
                fusion_seconds=result["fusion_seconds"],
                context_construction_seconds=(
                    result["context_seconds"]
                ),
                generation_seconds=(
                    generated.generation_seconds
                ),
                total_seconds=round(
                    perf_counter() - start, 4
                )
            ),
            warnings=warnings
        )
