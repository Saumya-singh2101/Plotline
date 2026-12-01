import logging
import math

from functools import lru_cache
from threading import RLock

from sentence_transformers import SentenceTransformer

from app.database.chroma import (
    EMBEDDING_MODEL,
    EMBEDDING_DIMENSION
)

logger = logging.getLogger(__name__)

_model_lock = RLock()

BATCH_SIZE = 32


@lru_cache(maxsize=1)
def _load_model():
    logger.info("Loading embedding model: %s", EMBEDDING_MODEL)

    model = SentenceTransformer(
        EMBEDDING_MODEL,
        device="cpu",
        trust_remote_code=False
    )

    dimension = model.get_sentence_embedding_dimension()

    if dimension != EMBEDDING_DIMENSION:
        raise RuntimeError(
            f"Expected {EMBEDDING_DIMENSION} dimensions, "
            f"received {dimension}"
        )

    model.eval()

    logger.info("Embedding model loaded successfully")

    return model


def get_embedding_model():
    with _model_lock:
        return _load_model()


class EmbeddingService:

    @staticmethod
    def get_max_tokens() -> int:
        model = get_embedding_model()
        return int(model.max_seq_length)

    @staticmethod
    def count_tokens(text: str) -> int:
        model = get_embedding_model()

        tokens = model.tokenizer.encode(
            text,
            add_special_tokens=True,
            truncation=False
        )

        return len(tokens)

    @classmethod
    def embed_texts(
        cls,
        texts: list[str]
    ) -> list[list[float]]:

        if not texts:
            return []

        cleaned_texts = []

        for text in texts:
            if not isinstance(text, str):
                raise TypeError("Embedding input must be text")

            text = text.strip()

            if not text:
                raise ValueError("Cannot embed empty text")

            cleaned_texts.append(text)

        model = get_embedding_model()

        max_tokens = cls.get_max_tokens()

        for index, text in enumerate(cleaned_texts):

            token_count = cls.count_tokens(text)

            if token_count > max_tokens:
                raise ValueError(
                    f"Text at index {index} contains "
                    f"{token_count} tokens. "
                    f"Maximum allowed: {max_tokens}"
                )

        with _model_lock:
            embeddings = model.encode(
                cleaned_texts,
                batch_size=BATCH_SIZE,
                convert_to_numpy=True,
                normalize_embeddings=True,
                show_progress_bar=False
            )

        vectors = embeddings.tolist()

        for vector in vectors:

            if len(vector) != EMBEDDING_DIMENSION:
                raise RuntimeError(
                    "Invalid embedding dimension"
                )

            if not all(math.isfinite(x) for x in vector):
                raise RuntimeError(
                    "Embedding contains invalid values"
                )

        return vectors

    @classmethod
    def embed_text(cls, text: str) -> list[float]:
        return cls.embed_texts([text])[0]

    @staticmethod
    def cosine_similarity(
        vector_a: list[float],
        vector_b: list[float]
    ) -> float:

        if len(vector_a) != len(vector_b):
            raise ValueError(
                "Embedding dimensions must match"
            )

        if not vector_a:
            raise ValueError("Vectors cannot be empty")

        dot_product = math.fsum(
            a * b for a, b in zip(vector_a, vector_b)
        )

        norm_a = math.sqrt(
            math.fsum(a * a for a in vector_a)
        )

        norm_b = math.sqrt(
            math.fsum(b * b for b in vector_b)
        )

        if norm_a == 0 or norm_b == 0:
            raise ValueError("Zero vector is not supported")

        similarity = dot_product / (norm_a * norm_b)

        return max(-1.0, min(1.0, similarity))
