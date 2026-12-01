from pydantic import ValidationError

from app.schemas.graph_rag import GraphRAGRequest


request = GraphRAGRequest(
    query="How is Elara connected to Lucian?"
)

assert request.mode == "hybrid"

assert request.max_graph_depth == 2

assert request.vector_top_k == 5

assert request.graph_top_k == 10

print("Default configuration: PASSED")


for mode in ["vector", "graph", "hybrid"]:

    request = GraphRAGRequest(
        query="Who betrayed Eldoria?",
        mode=mode
    )

    assert request.mode == mode

print("Retrieval mode validation: PASSED")


invalid_requests = [
    {"query": "   "},
    {"query": "Test", "mode": "invalid"},
    {"query": "Test", "max_graph_depth": 100},
    {"query": "Test", "vector_top_k": 0},
    {"query": "Test", "graph_top_k": 1000},
    {"query": "Test", "context_token_budget": 100000}
]


for data in invalid_requests:

    try:

        GraphRAGRequest(**data)

    except ValidationError:
        continue

    raise AssertionError(
        "Invalid GraphRAG request was accepted"
    )


print("Invalid input rejection: PASSED")

print("\nALL GRAPHRAG SCHEMA TESTS PASSED")
