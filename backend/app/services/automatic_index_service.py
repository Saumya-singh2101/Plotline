import logging

from uuid import UUID
from time import perf_counter

from pydantic import BaseModel

from app.schemas.vector import VectorIndexRequest
from app.services.vector_index_service import VectorIndexService


logger = logging.getLogger(__name__)


class AutomaticIndexResult(BaseModel):

    status: str

    indexed_count: int = 0

    chunk_count: int = 0

    processing_time_seconds: float = 0.0

    warning: str | None = None


class AutomaticIndexService:

    @classmethod
    def index_analyzed_revision(
        cls,
        user_id: UUID,
        story_id: UUID,
        chapter_id: UUID,
        revision_id: UUID,
        chapter_number: int,
        content: str
    ) -> AutomaticIndexResult:

        start = perf_counter()

        try:

            request = VectorIndexRequest(
                user_id=user_id,
                story_id=story_id,
                chapter_id=chapter_id,
                revision_id=revision_id,
                chapter_number=chapter_number,
                content=content
            )

            result = VectorIndexService.index_revision(
                request
            )

            logger.info(
                "Automatic vector indexing completed: "
                "revision=%s chunks=%s",
                revision_id,
                result.indexed_count
            )

            return AutomaticIndexResult(
                status="completed",
                indexed_count=result.indexed_count,
                chunk_count=result.chunk_count,
                processing_time_seconds=round(
                    perf_counter() - start,
                    4
                )
            )

        except Exception as exc:

            logger.error(
                "Automatic vector indexing failed: "
                "revision=%s error_type=%s",
                revision_id,
                type(exc).__name__
            )

            return AutomaticIndexResult(
                status="failed",
                processing_time_seconds=round(
                    perf_counter() - start,
                    4
                ),
                warning=(
                    "Semantic memory indexing failed. "
                    "Chapter indexing can be retried separately."
                )
            )
