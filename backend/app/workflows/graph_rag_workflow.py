from typing import TypedDict
from time import perf_counter

from langgraph.graph import StateGraph, START, END

from app.schemas.graph_rag import (
    InternalGraphRAGRequest,
    HybridEvidence
)

from app.services.hybrid_retrieval_service import (
    HybridRetrievalService,
    HybridRetrievalResult
)

from app.services.fusion_service import FusionService

from app.services.context_builder_service import (
    ContextBuilderService,
    ContextResult
)

from app.services.answer_generation_service import (
    AnswerGenerationService,
    GeneratedAnswer
)


class GraphRAGState(TypedDict, total=False):

    request: InternalGraphRAGRequest
    retrieval: HybridRetrievalResult
    fused_evidence: list[HybridEvidence]
    context: ContextResult
    generated_answer: GeneratedAnswer
    fusion_seconds: float
    context_seconds: float
    status: str


def retrieve_node(state: GraphRAGState):

    return {
        "retrieval": HybridRetrievalService.retrieve(
            state["request"]
        )
    }


def fusion_node(state: GraphRAGState):

    start = perf_counter()

    evidence = FusionService.fuse(
        state["retrieval"],
        top_k=30
    )

    return {
        "fused_evidence": evidence,
        "fusion_seconds": round(
            perf_counter() - start, 4
        )
    }


def context_node(state: GraphRAGState):

    start = perf_counter()

    context = ContextBuilderService.build(
        evidence=state["fused_evidence"],
        token_budget=(
            state["request"].context_token_budget
        )
    )

    return {
        "context": context,
        "context_seconds": round(
            perf_counter() - start, 4
        )
    }


def generation_node(state: GraphRAGState):

    answer = AnswerGenerationService.generate(
        query=state["request"].query,
        context=state["context"]
    )

    return {
        "generated_answer": answer,
        "status": "completed"
    }


builder = StateGraph(GraphRAGState)

builder.add_node("retrieve", retrieve_node)
builder.add_node("fuse", fusion_node)
builder.add_node("build_context", context_node)
builder.add_node("generate_answer", generation_node)

builder.add_edge(START, "retrieve")
builder.add_edge("retrieve", "fuse")
builder.add_edge("fuse", "build_context")
builder.add_edge("build_context", "generate_answer")
builder.add_edge("generate_answer", END)

graph_rag_workflow = builder.compile()
