import hashlib
import logging

from time import perf_counter

from app.database.chroma import (
    EMBEDDING_MODEL,
    EMBEDDING_DIMENSION
)

from app.schemas.vector import (
    VectorIndexRequest,
    VectorIndexResult
)

from app.services.chunking_service import ChunkingService
from app.services.embedding_service import EmbeddingService
from app.repositories.vector_repository import VectorRepository


logger = logging.getLogger(__name__)


class VectorIndexService:

    @staticmethod
    def generate_content_hash(content: str) -> str:

        return hashlib.sha256(
            content.encode("utf-8")
        ).hexdigest()

    @classmethod
    def index_revision(
        cls,
        request: VectorIndexRequest
    ) -> VectorIndexResult:

        start = perf_counter()

        if not request.content.strip():
            raise ValueError("Cannot index empty content")

        content_hash = cls.generate_content_hash(
            request.content
        )

        chunking_result = ChunkingService.chunk_text(
            request.content
        )

        chunks = chunking_result.chunks

        documents = [
            chunk.text for chunk in chunks
        ]

        embeddings = EmbeddingService.embed_texts(
            documents
        )

        ids = []

        metadatas = []

        for chunk in chunks:

            vector_id = VectorRepository.generate_vector_id(
                user_id=request.user_id,
                story_id=request.story_id,
                chapter_id=request.chapter_id,
                revision_id=request.revision_id,
                chunk_index=chunk.chunk_index
            )

            ids.append(vector_id)

            metadatas.append({
                "user_id": str(request.user_id),
                "story_id": str(request.story_id),
                "chapter_id": str(request.chapter_id),
                "revision_id": str(request.revision_id),
                "chapter_number": request.chapter_number,
                "chunk_index": chunk.chunk_index,
                "token_count": chunk.token_count,
                "start_offset": chunk.start_offset,
                "end_offset": chunk.end_offset,
                "content_hash": content_hash,
                "embedding_model": EMBEDDING_MODEL,
                "schema_version": 1
            })

        indexed_count = (
            VectorRepository.replace_revision_vectors(
                user_id=request.user_id,
                story_id=request.story_id,
                chapter_id=request.chapter_id,
                revision_id=request.revision_id,
                ids=ids,
                documents=documents,
                embeddings=embeddings,
                metadatas=metadatas
            )
        )

        elapsed = perf_counter() - start

        logger.info(
            "Revision indexing completed: "
            "revision=%s chunks=%s elapsed=%.3fs",
            request.revision_id,
            indexed_count,
            elapsed
        )

        return VectorIndexResult(
            story_id=request.story_id,
            chapter_id=request.chapter_id,
            revision_id=request.revision_id,
            chunk_count=len(chunks),
            indexed_count=indexed_count,
            embedding_dimension=EMBEDDING_DIMENSION,
            embedding_model=EMBEDDING_MODEL,
            content_hash=content_hash,
            processing_time_seconds=round(elapsed, 4),
            status="completed"
        )
