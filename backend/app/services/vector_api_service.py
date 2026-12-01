from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.services.story_service import StoryService
from app.services.chapter_service import ChapterService

from app.schemas.vector import VectorIndexRequest
from app.schemas.retrieval import RetrievalRequest
from app.schemas.semantic_search import SemanticSearchRequest

from app.services.vector_index_service import VectorIndexService
from app.services.retrieval_service import RetrievalService
from app.services.embedding_service import EmbeddingService


class VectorAPIService:

    @classmethod
    def index_chapter(
        cls,
        db: Session,
        chapter_id: UUID,
        user_id: UUID
    ):

        chapter = ChapterService.get_chapter(
            db,
            chapter_id,
            user_id,
            lock=True
        )

        revision = db.execute(
            text("""
                SELECT revision_id, content
                FROM chapter_revisions
                WHERE chapter_id = :chapter_id
                ORDER BY created_at DESC, revision_id DESC
                LIMIT 1
            """),
            {"chapter_id": chapter_id}
        ).mappings().first()

        if revision is None:
            raise HTTPException(
                status_code=409,
                detail="Chapter revision not found"
            )

        if revision["content"] != chapter.content:
            raise HTTPException(
                status_code=409,
                detail="Chapter revision is out of sync"
            )

        if not chapter.content.strip():
            raise HTTPException(
                status_code=422,
                detail="Cannot index empty chapter"
            )

        request = VectorIndexRequest(
            user_id=user_id,
            story_id=chapter.story_id,
            chapter_id=chapter.chapter_id,
            revision_id=revision["revision_id"],
            chapter_number=chapter.chapter_number,
            content=chapter.content
        )

        db.rollback()

        return VectorIndexService.index_revision(request)

    @classmethod
    def search_story(
        cls,
        db: Session,
        story_id: UUID,
        user_id: UUID,
        data: SemanticSearchRequest
    ):

        StoryService.get_story(
            db,
            story_id,
            user_id
        )

        if data.chapter_id is not None:

            chapter = ChapterService.get_chapter(
                db,
                data.chapter_id,
                user_id
            )

            if chapter.story_id != story_id:
                raise HTTPException(
                    status_code=404,
                    detail="Chapter not found in story"
                )

        params = {
            "story_id": story_id
        }

        conditions = ["c.story_id = :story_id"]

        if data.chapter_id is not None:

            conditions.append(
                "c.chapter_id = :chapter_id"
            )

            params["chapter_id"] = data.chapter_id

        if data.revision_id is not None:

            conditions.append(
                "r.revision_id = :revision_id"
            )

            params["revision_id"] = data.revision_id

            statement = """
                SELECT r.revision_id
                FROM chapter_revisions r
                JOIN chapters c
                    ON c.chapter_id = r.chapter_id
            """

        else:

            statement = """
                SELECT r.revision_id
                FROM chapters c
                JOIN LATERAL (
                    SELECT revision_id, content
                    FROM chapter_revisions
                    WHERE chapter_id = c.chapter_id
                    ORDER BY created_at DESC, revision_id DESC
                    LIMIT 1
                ) r ON TRUE
            """

            conditions.append(
                "r.content = c.content"
            )

        statement += (
            " WHERE " + " AND ".join(conditions)
        )

        revision_ids = db.execute(
            text(statement),
            params
        ).scalars().all()

        if data.revision_id is not None and not revision_ids:
            raise HTTPException(
                status_code=404,
                detail="Revision not found in story"
            )

        query = data.query.strip()

        if not query:
            raise HTTPException(
                status_code=422,
                detail="Search query cannot be empty"
            )

        request = RetrievalRequest(
            user_id=user_id,
            story_id=story_id,
            query=query,
            top_k=data.top_k,
            chapter_id=data.chapter_id,
            revision_id=data.revision_id,
            min_similarity=data.min_similarity,
            allowed_revision_ids=revision_ids
        )

        db.rollback()

        if EmbeddingService.count_tokens(query) > (
            EmbeddingService.get_max_tokens()
        ):
            raise HTTPException(
                status_code=422,
                detail="Search query exceeds model token limit"
            )

        result = RetrievalService.retrieve(request)

        allowed = set(revision_ids)

        if any(
            item.revision_id not in allowed
            for item in result.results
        ):
            raise RuntimeError(
                "Unauthorized revision returned by retrieval"
            )

        return result
