import json

from uuid import uuid4
from time import perf_counter
from unittest.mock import patch
from pathlib import Path

import chromadb

from app.schemas.vector import VectorIndexRequest
from app.schemas.retrieval import RetrievalRequest

from app.services.embedding_service import EmbeddingService
from app.services.vector_index_service import VectorIndexService
from app.services.retrieval_service import RetrievalService

from app.services.retrieval_evaluation_service import (
    RetrievalEvaluationService
)


TOP_K = 3

PASSAGES = [
    (
        "Lucian betrayed Eldoria and secretly joined "
        "the Shadow Brotherhood."
    ),
    (
        "Princess Elara had silver hair, violet eyes "
        "and pale skin."
    ),
    (
        "Rowan was a royal knight who protected "
        "the kingdom and secretly loved Elara."
    ),
    (
        "King Aldric ruled Eldoria and ordered "
        "an investigation into the betrayal."
    ),
    (
        "Lord Varek commanded the Shadow Brotherhood "
        "from its hidden fortress."
    ),
    (
        "Lucian travelled across the mountains "
        "to the kingdom of Drakmoor."
    ),
    (
        "The royal festival celebrated the harvest "
        "with music, dancing and food."
    ),
    (
        "An ancient magical sword was hidden "
        "inside the abandoned temple."
    )
]


QUERIES = [
    {
        "query": "Who committed treachery against Eldoria?",
        "relevant": [0]
    },
    {
        "query": "What colour were Elara's eyes?",
        "relevant": [1]
    },
    {
        "query": "Which knight was in love with the princess?",
        "relevant": [2]
    },
    {
        "query": "Who governed the kingdom of Eldoria?",
        "relevant": [3]
    },
    {
        "query": "Who was the leader of the Shadow Brotherhood?",
        "relevant": [4]
    },
    {
        "query": "Where did Lucian journey after leaving?",
        "relevant": [5]
    },
    {
        "query": "How did people celebrate the harvest?",
        "relevant": [6]
    },
    {
        "query": "Where was the enchanted weapon concealed?",
        "relevant": [7]
    },
    {
        "query": "What do we know about Lucian?",
        "relevant": [0, 5]
    },
    {
        "query": "Tell me about the Shadow Brotherhood.",
        "relevant": [0, 4]
    }
]


def verify_metrics():

    retrieved = ["a", "b", "c"]

    relevant = {"a", "c", "d"}

    result = RetrievalEvaluationService.evaluate_query(
        retrieved,
        relevant,
        k=3
    )

    assert abs(
        result["precision_at_k"] - 2 / 3
    ) < 1e-9

    assert abs(
        result["recall_at_k"] - 2 / 3
    ) < 1e-9

    assert result["reciprocal_rank"] == 1.0

    assert result["hit_at_k"] == 1.0

    assert RetrievalEvaluationService.reciprocal_rank(
        ["x", "a"],
        {"a"}
    ) == 0.5

    assert RetrievalEvaluationService.hit_at_k(
        ["x"],
        {"a"},
        1
    ) == 0.0

    print("Metric calculation tests: PASSED")


verify_metrics()


client = chromadb.EphemeralClient()

collection = client.create_collection(
    name="plotline_benchmark_" + uuid4().hex,
    embedding_function=None,
    configuration={
        "hnsw": {
            "space": "cosine"
        }
    }
)


user_id = uuid4()

story_id = uuid4()

chapter_ids = []

evaluations = []

latencies = []

query_results = []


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

        print("\n===== PLOTLINE RETRIEVAL BENCHMARK =====")

        print("Loading embedding model...")

        EmbeddingService.embed_text(
            "Model warm-up"
        )

        index_start = perf_counter()

        for number, passage in enumerate(
            PASSAGES,
            start=1
        ):

            chapter_id = uuid4()

            chapter_ids.append(str(chapter_id))

            VectorIndexService.index_revision(
                VectorIndexRequest(
                    user_id=user_id,
                    story_id=story_id,
                    chapter_id=chapter_id,
                    revision_id=uuid4(),
                    chapter_number=number,
                    content=passage
                )
            )

        indexing_seconds = (
            perf_counter() - index_start
        )

        print("Indexed passages:", len(PASSAGES))

        print("Stored vectors:", collection.count())

        RetrievalService.retrieve(
            RetrievalRequest(
                user_id=user_id,
                story_id=story_id,
                query=QUERIES[0]["query"],
                top_k=TOP_K
            )
        )

        for case in QUERIES:

            relevant_ids = {
                chapter_ids[index]
                for index in case["relevant"]
            }

            start = perf_counter()

            result = RetrievalService.retrieve(
                RetrievalRequest(
                    user_id=user_id,
                    story_id=story_id,
                    query=case["query"],
                    top_k=TOP_K
                )
            )

            elapsed = perf_counter() - start

            retrieved_ids = list(
                dict.fromkeys(
                    str(item.chapter_id)
                    for item in result.results
                )
            )

            metrics = (
                RetrievalEvaluationService.evaluate_query(
                    retrieved_ids,
                    relevant_ids,
                    TOP_K
                )
            )

            evaluations.append(metrics)

            latencies.append(elapsed)

            query_results.append({
                "query": case["query"],
                "relevant_passage_numbers": [
                    index + 1
                    for index in case["relevant"]
                ],
                "retrieved_passages": [
                    {
                        "chapter_number": item.chapter_number,
                        "text": item.text,
                        "similarity": item.similarity
                    }
                    for item in result.results
                ],
                "metrics": metrics,
                "latency_ms": round(elapsed * 1000, 3)
            })

            print("\nQUERY:", case["query"])

            for item in result.results:

                print(
                    f"Rank {item.rank}: "
                    f"{item.similarity:.4f} | "
                    f"{item.text}"
                )

            print("Metrics:", metrics)

        summary = RetrievalEvaluationService.aggregate(
            evaluations,
            latencies
        )

        report = {
            "benchmark": "Plotline semantic retrieval v1",
            "embedding_model": (
                "sentence-transformers/all-MiniLM-L6-v2"
            ),
            "top_k": TOP_K,
            "dataset_passages": len(PASSAGES),
            "indexing_seconds": round(
                indexing_seconds,
                4
            ),
            "summary": summary,
            "query_results": query_results
        }

        print("\n===== BENCHMARK SUMMARY =====")

        print(json.dumps(summary, indent=2))

        output = Path(
            "benchmarks/retrieval_baseline.json"
        )

        output.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        output.write_text(
            json.dumps(report, indent=2),
            encoding="utf-8"
        )

        print("\nReport saved:", output)

finally:

    client.delete_collection(collection.name)
