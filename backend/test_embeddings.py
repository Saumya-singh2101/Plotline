import math

from time import perf_counter

from app.services.embedding_service import EmbeddingService


texts = [
    "The princess secretly loved the royal knight.",
    "The royal daughter was in love with a soldier.",
    "A computer processor executes machine instructions."
]

start = perf_counter()

vectors = EmbeddingService.embed_texts(texts)

elapsed = perf_counter() - start

related_score = EmbeddingService.cosine_similarity(
    vectors[0],
    vectors[1]
)

unrelated_score = EmbeddingService.cosine_similarity(
    vectors[0],
    vectors[2]
)

print("\n===== PLOTLINE EMBEDDING TEST =====")

print("Number of embeddings:", len(vectors))
print("Embedding dimension:", len(vectors[0]))
print("Maximum tokens:", EmbeddingService.get_max_tokens())

print(
    "Vector magnitude:",
    round(math.sqrt(sum(x * x for x in vectors[0])), 6)
)

print("Related text similarity:", round(related_score, 4))

print(
    "Unrelated text similarity:",
    round(unrelated_score, 4)
)

print("Elapsed seconds:", round(elapsed, 4))

assert len(vectors) == 3

assert all(len(vector) == 384 for vector in vectors)

assert all(
    math.isclose(
        math.sqrt(sum(x * x for x in vector)),
        1.0,
        abs_tol=1e-5
    )
    for vector in vectors
)

assert related_score > unrelated_score

try:
    EmbeddingService.embed_text(" ")
except ValueError:
    print("Empty input validation: PASSED")
else:
    raise AssertionError("Empty input was accepted")

try:
    EmbeddingService.embed_text("word " * 300)
except ValueError:
    print("Token limit validation: PASSED")
else:
    raise AssertionError("Oversized input was accepted")

print("\nALL EMBEDDING TESTS PASSED")
