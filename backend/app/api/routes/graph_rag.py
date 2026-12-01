import logging

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from groq import APIError, RateLimitError

from app.database.postgres import get_db
from app.security.auth import get_current_user
from app.schemas.auth import UserResponse

from app.schemas.graph_rag import (
    GraphRAGRequest,
    InternalGraphRAGRequest,
    GraphRAGResponse
)

from app.services.story_service import StoryService
from app.services.graph_rag_service import GraphRAGService
from app.services.embedding_service import EmbeddingService


logger = logging.getLogger(__name__)

router = APIRouter(tags=["Hybrid GraphRAG"])


@router.post(
    "/stories/{story_id}/ask",
    response_model=GraphRAGResponse
)
def ask_story(
    story_id: UUID,
    data: GraphRAGRequest,
    db: Session = Depends(get_db),
    user: UserResponse = Depends(get_current_user)
):

    try:

        StoryService.get_story(
            db,
            story_id,
            user.user_id
        )

        revision_ids = db.execute(
            text("""
                SELECT r.revision_id
                FROM chapters c
                JOIN LATERAL (
                    SELECT revision_id, content
                    FROM chapter_revisions
                    WHERE chapter_id = c.chapter_id
                    ORDER BY created_at DESC, revision_id DESC
                    LIMIT 1
                ) r ON TRUE
                WHERE c.story_id = :story_id
                AND r.content = c.content
            """),
            {"story_id": story_id}
        ).scalars().all()

        request = InternalGraphRAGRequest(
            **data.model_dump(),
            user_id=user.user_id,
            story_id=story_id,
            allowed_revision_ids=revision_ids
        )

        db.rollback()

        if data.mode in ("vector", "hybrid"):

            if EmbeddingService.count_tokens(data.query) > (
                EmbeddingService.get_max_tokens()
            ):

                raise HTTPException(
                    status_code=422,
                    detail="Query exceeds embedding token limit"
                )

        return GraphRAGService.answer(request)

    except HTTPException:
        raise

    except RateLimitError as exc:

        raise HTTPException(
            status_code=429,
            detail="AI rate limit exceeded"
        ) from exc

    except APIError as exc:

        logger.error(
            "GraphRAG provider failure: type=%s status=%s",
            type(exc).__name__,
            getattr(exc, "status_code", None)
        )

        raise HTTPException(
            status_code=502,
            detail="AI provider request failed"
        ) from exc

    except Exception as exc:

        logger.exception("GraphRAG request failed")

        raise HTTPException(
            status_code=500,
            detail="GraphRAG request failed"
        ) from exc
