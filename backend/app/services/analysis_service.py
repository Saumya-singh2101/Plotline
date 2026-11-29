import time
import logging

from uuid import UUID

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.config import settings

from app.services.chapter_service import ChapterService

from app.services.extraction_service import (
    CharacterExtractionService
)

from app.services.relationship_service import (
    RelationshipExtractionService
)

from app.schemas.analysis import ChapterAnalysisResponse


logger = logging.getLogger(__name__)


class AnalysisService:

    @staticmethod
    def analyze_chapter(
        db: Session,
        chapter_id: UUID,
        user_id: UUID
    ) -> ChapterAnalysisResponse:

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

        story_id = chapter.story_id
        chapter_number = chapter.chapter_number
        revision_id = latest_revision.revision_id
        chapter_content = latest_revision.content

        # Release database transaction before AI inference
        db.rollback()

        pipeline_start = time.perf_counter()

        # Stage 1: Character extraction

        character_start = time.perf_counter()

        character_result = (
            CharacterExtractionService.extract_characters(
                chapter_content
            )
        )

        character_time = (
            time.perf_counter() - character_start
        )

        # Stage 2: Entity and relationship extraction

        relationship_start = time.perf_counter()

        relationship_result = (
            RelationshipExtractionService.extract_relationships(
                chapter_content
            )
        )

        relationship_time = (
            time.perf_counter() - relationship_start
        )

        # Stage 3: Combine warnings

        warnings = [
            f"Character extraction: {warning}"
            for warning in character_result.warnings
        ]

        warnings.extend(
            f"Relationship extraction: {warning}"
            for warning in relationship_result.warnings
        )

        total_time = (
            time.perf_counter() - pipeline_start
        )

        logger.info(
            "Chapter analysis completed: "
            "%d characters, %d entities, "
            "%d relationships in %.2f seconds",
            len(character_result.characters),
            len(relationship_result.entities),
            len(relationship_result.relationships),
            total_time
        )

        return ChapterAnalysisResponse(
            story_id=story_id,
            chapter_id=chapter_id,
            chapter_number=chapter_number,
            revision_id=revision_id,

            character_count=len(
                character_result.characters
            ),

            entity_count=len(
                relationship_result.entities
            ),

            relationship_count=len(
                relationship_result.relationships
            ),

            characters=character_result.characters,

            entities=relationship_result.entities,

            relationships=relationship_result.relationships,

            character_extraction_seconds=round(
                character_time, 3
            ),

            relationship_extraction_seconds=round(
                relationship_time, 3
            ),

            processing_time_seconds=round(
                total_time, 3
            ),

            model_used=settings.GROQ_MODEL,

            warnings=warnings
        )