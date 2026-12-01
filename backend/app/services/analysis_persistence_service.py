import logging

from uuid import UUID

from app.services.graph_persistence_service import (
    GraphPersistenceService
)

from app.services.automatic_index_service import (
    AutomaticIndexService,
    AutomaticIndexResult
)


logger = logging.getLogger(__name__)


class AnalysisPersistenceService:

    @classmethod
    def persist(
        cls,
        analysis,
        user_id: UUID,
        content: str
    ) -> AutomaticIndexResult:

        GraphPersistenceService.persist_analysis(
            analysis,
            user_id
        )

        result = AutomaticIndexService.index_analyzed_revision(
            user_id=user_id,
            story_id=analysis.story_id,
            chapter_id=analysis.chapter_id,
            revision_id=analysis.revision_id,
            chapter_number=analysis.chapter_number,
            content=content
        )

        logger.info(
            "Analysis persistence completed: "
            "revision=%s semantic_memory=%s",
            analysis.revision_id,
            result.status
        )

        return result
