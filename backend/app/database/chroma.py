import logging
import os

from functools import lru_cache
from pathlib import Path

import chromadb

logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parents[2]

CHROMA_PATH = Path(
    os.getenv(
        "CHROMA_PATH",
        str(BASE_DIR / "data" / "chroma")
    )
).resolve()

COLLECTION_NAME = "plotline_narrative_v1"

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

EMBEDDING_DIMENSION = 384


@lru_cache(maxsize=1)
def get_chroma_client():
    CHROMA_PATH.mkdir(parents=True, exist_ok=True)

    client = chromadb.PersistentClient(
        path=str(CHROMA_PATH)
    )

    logger.info("ChromaDB client initialized")

    return client


@lru_cache(maxsize=1)
def get_narrative_collection():
    client = get_chroma_client()

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=None,
        configuration={
            "hnsw": {
                "space": "cosine"
            }
        },
        metadata={
            "embedding_model": EMBEDDING_MODEL,
            "embedding_dimension": EMBEDDING_DIMENSION,
            "schema_version": 1
        }
    )

    metadata = collection.metadata or {}

    if metadata.get("embedding_model") != EMBEDDING_MODEL:
        raise RuntimeError(
            "ChromaDB embedding model mismatch"
        )

    if metadata.get("embedding_dimension") != EMBEDDING_DIMENSION:
        raise RuntimeError(
            "ChromaDB embedding dimension mismatch"
        )

    return collection


def test_chroma_connection():
    client = get_chroma_client()

    heartbeat = client.heartbeat()

    collection = get_narrative_collection()

    return {
        "status": "connected",
        "database": "ChromaDB",
        "heartbeat": heartbeat,
        "storage_path": str(CHROMA_PATH),
        "collection": collection.name,
        "embedding_model": EMBEDDING_MODEL,
        "embedding_dimension": EMBEDDING_DIMENSION,
        "document_count": collection.count()
    }
