import logging

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.postgres import get_db
from app.security.auth import get_current_user
from app.schemas.auth import UserResponse

from app.schemas.vector import VectorIndexResult
from app.schemas.retrieval import RetrievalResponse
from app.schemas.semantic_search import SemanticSearchRequest

from app.services.vector_api_service import VectorAPIService


logger = logging.getLogger(__name__)


router = APIRouter(
    tags=["Semantic Memory"]
)


@router.post(
    "/chapters/{chapter_id}/index",
    response_model=VectorIndexResult
)
def index_chapter(
    chapter_id: UUID,
    db: Session = Depends(get_db),
    current_user: UserResponse = Depends(get_current_user)
):

    try:

        return VectorAPIService.index_chapter(
            db=db,
            chapter_id=chapter_id,
            user_id=current_user.user_id
        )

    except HTTPException:
        raise

    except Exception as exc:

        logger.error(
            "Chapter indexing failed: chapter=%s type=%s",
            chapter_id,
            type(exc).__name__
        )

        raise HTTPException(
            status_code=500,
            detail="Chapter indexing failed"
        ) from exc


@router.post(
    "/stories/{story_id}/search",
    response_model=RetrievalResponse
)
def search_story(
    story_id: UUID,
    data: SemanticSearchRequest,
    db: Session = Depends(get_db),
    current_user: UserResponse = Depends(get_current_user)
):

    try:

        return VectorAPIService.search_story(
            db=db,
            story_id=story_id,
            user_id=current_user.user_id,
            data=data
        )

    except HTTPException:
        raise

    except Exception as exc:

        logger.error(
            "Semantic search failed: story=%s type=%s",
            story_id,
            type(exc).__name__
        )

        raise HTTPException(
            status_code=500,
            detail="Semantic search failed"
        ) from exc
