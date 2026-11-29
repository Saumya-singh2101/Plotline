import time
import logging

from uuid import UUID
from app.services.graph_persistence_service import (
    GraphPersistenceService
)

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.config import settings

from app.services.chapter_service import ChapterService

from app.schemas.analysis import ChapterAnalysisResponse

from app.workflows.analysis_graph import analysis_graph


logger = logging.getLogger(__name__)


class AnalysisService:

    @staticmethod
    def analyze_chapter(
        db: Session,
        chapter_id: UUID,
        user_id: UUID
    ) -> ChapterAnalysisResponse:

        # Stage 1: Retrieve authorized chapter

        chapter = ChapterService.get_chapter(
            db,
            chapter_id,
            user_id,
            lock=True
        )

        revisions = ChapterService.get_revisions(
            db,
            chapter_id,
            user_id
        )

        if not revisions:
            raise HTTPException(
                status_code=409,
                detail="Chapter revision not found"
            )

        latest_revision = revisions[0]

        if latest_revision.content != chapter.content:
            raise HTTPException(
                status_code=409,
                detail="Chapter revision is inconsistent"
            )

        # Stage 2: Capture revision snapshot

        story_id = chapter.story_id
        chapter_number = chapter.chapter_number
        revision_id = latest_revision.revision_id
        chapter_content = latest_revision.content

        # Release database transaction

        db.rollback()

        # Stage 3: Execute LangGraph workflow

        start_time = time.perf_counter()

        logger.info(
            "Starting LangGraph analysis for chapter %s",
            chapter_id
        )

        result = analysis_graph.invoke(
            {
                "chapter_content": chapter_content
            },
            config={
                "max_concurrency": 2
            }
        )

        total_time = time.perf_counter() - start_time

        # Stage 4: Verify workflow completion

        if result.get("status") != "completed":
            raise RuntimeError(
                "LangGraph workflow did not complete"
            )

        character_result = result["character_result"]

        relationship_result = result["relationship_result"]

        resolution_result = result["resolution_result"]

        reconciled_relationships = result[
            "reconciled_relationships"
        ]

        logger.info(
            "Chapter analysis completed: "
            "%d characters, %d resolved entities, "
            "%d relationships in %.2f seconds",
            result["character_count"],
            result["entity_count"],
            result["relationship_count"],
            total_time
        )

        # Stage 5: Construct final API response

        analysis = ChapterAnalysisResponse(

            story_id=story_id,

            chapter_id=chapter_id,

            chapter_number=chapter_number,

            revision_id=revision_id,

            character_count=result["character_count"],

            entity_count=result["entity_count"],

            relationship_count=result["relationship_count"],

            characters=character_result.characters,

            entities=relationship_result.entities,

            relationships=reconciled_relationships,

            entity_resolution=resolution_result,

            character_extraction_seconds=(
                result["character_extraction_seconds"]
            ),

            relationship_extraction_seconds=(
                result["relationship_extraction_seconds"]
            ),

            entity_resolution_seconds=(
                result["entity_resolution_seconds"]
            ),

            processing_time_seconds=round(
                total_time, 3
            ),

            model_used=settings.GROQ_MODEL,

            warnings=result["warnings"]
        )

        GraphPersistenceService.persist_analysis(
            analysis=analysis,
            user_id=user_id
        )

        return analysis